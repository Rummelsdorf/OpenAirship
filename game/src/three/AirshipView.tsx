import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { hullGeometry } from '../physics';
import type { AirshipDesign } from '../types';
import { buildAirship, disposeObject } from './airshipModel';

type ViewMode = 'hangar' | 'tunnel';

interface Props {
  design: AirshipDesign;
  mode: ViewMode;
  windSpeed: number;
  running: boolean;
}

interface SceneState {
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  renderer: THREE.WebGLRenderer;
  controls: OrbitControls;
  airship: THREE.Group | null;
  tunnelFrame: THREE.LineSegments | null;
  grid: THREE.GridHelper;
  particles: THREE.Points;
  particlePositions: Float32Array;
  particleMaterial: THREE.PointsMaterial;
  bounds: { length: number; diameter: number };
  initialized: boolean;
  frameId: number;
}

function randomInRange(min: number, max: number): number {
  return min + Math.random() * (max - min);
}

function makeParticles(count: number, length: number, diameter: number) {
  const positions = new Float32Array(count * 3);
  for (let i = 0; i < count; i += 1) {
    positions[i * 3] = randomInRange(-length * 0.7, length * 0.7);
    positions[i * 3 + 1] = randomInRange(-diameter * 0.9, diameter * 0.9);
    positions[i * 3 + 2] = randomInRange(-diameter * 0.9, diameter * 0.9);
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  const material = new THREE.PointsMaterial({
    color: '#4cc9f0',
    size: Math.max(0.25, length * 0.004),
    transparent: true,
    opacity: 0.65,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    sizeAttenuation: true,
  });
  return { geometry, material, positions };
}

export function AirshipView({ design, mode, windSpeed, running }: Props) {
  const hostRef = useRef<HTMLDivElement>(null);
  const stateRef = useRef<SceneState | null>(null);
  const propsRef = useRef({ mode, windSpeed, running });
  const readyRef = useRef(false);
  const [ready, setReady] = useState(false);
  const [viewError, setViewError] = useState<string | null>(null);

  useEffect(() => {
    propsRef.current = { mode, windSpeed, running };
    const state = stateRef.current;
    if (!state) return;
    if (state.tunnelFrame) state.tunnelFrame.visible = mode === 'tunnel';
    state.particleMaterial.opacity = mode === 'tunnel' ? (running ? 0.7 : 0.22) : 0;
  }, [mode, windSpeed, running]);

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return undefined;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#07111f');
    scene.fog = new THREE.Fog('#07111f', 300, 1800);

    const camera = new THREE.PerspectiveCamera(
      45,
      Math.max(host.clientWidth, 1) / Math.max(host.clientHeight, 1),
      0.1,
      12_000,
    );
    camera.position.set(160, 80, 160);

    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true });
    } catch (error) {
      setViewError(
        error instanceof Error ? error.message : 'WebGL is unavailable in this browser.',
      );
      return undefined;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.1;
    host.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.target.set(0, 0, 0);
    controls.minDistance = 20;
    controls.maxDistance = 4000;
    controls.maxPolarAngle = Math.PI * 0.88;

    const hemisphere = new THREE.HemisphereLight('#bfe7ff', '#081420', 1.25);
    scene.add(hemisphere);

    const keyLight = new THREE.DirectionalLight('#ffffff', 2.3);
    keyLight.position.set(180, 260, 220);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight('#4cc9f0', 1.1);
    rimLight.position.set(-220, 100, -160);
    scene.add(rimLight);

    const grid = new THREE.GridHelper(4000, 80, '#1c3b5a', '#10263a');
    grid.position.y = -40;
    scene.add(grid);

    const initialLength = 150;
    const initialDiameter = 30;
    const particleData = makeParticles(1100, initialLength, initialDiameter);
    const particles = new THREE.Points(particleData.geometry, particleData.material);
    scene.add(particles);

    const tunnelFrame = new THREE.LineSegments(
      new THREE.EdgesGeometry(
        new THREE.BoxGeometry(initialLength * 1.5, initialDiameter * 2, initialDiameter * 2),
      ),
      new THREE.LineBasicMaterial({
        color: '#2b6f8f',
        transparent: true,
        opacity: 0.45,
      }),
    );
    tunnelFrame.visible = false;
    scene.add(tunnelFrame);

    const state: SceneState = {
      scene,
      camera,
      renderer,
      controls,
      airship: null,
      tunnelFrame,
      grid,
      particles,
      particlePositions: particleData.positions,
      particleMaterial: particleData.material,
      bounds: { length: initialLength, diameter: initialDiameter },
      initialized: false,
      frameId: 0,
    };
    stateRef.current = state;

    const resize = () => {
      const width = Math.max(host.clientWidth, 1);
      const height = Math.max(host.clientHeight, 1);
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    };
    const observer = new ResizeObserver(resize);
    observer.observe(host);
    resize();

    let lastTime = performance.now();
    const animate = (now: number) => {
      state.frameId = requestAnimationFrame(animate);
      const delta = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;
      const current = propsRef.current;
      controls.update();

      if (state.airship) {
        const propellers = state.airship.userData.propellers as THREE.Object3D[] | undefined;
        const spin = current.mode === 'tunnel' && current.running ? 14 : 2;
        propellers?.forEach((propeller) => {
          propeller.rotation.x += delta * spin;
        });
      }

      if (current.mode === 'tunnel' && current.running) {
        const travel = Math.max(2, current.windSpeed) * delta * 0.8;
        const positions = state.particlePositions;
        const halfLength = state.bounds.length * 0.7;
        const halfDiameter = state.bounds.diameter * 0.9;
        for (let i = 0; i < positions.length; i += 3) {
          positions[i] += travel;
          if (positions[i] > halfLength) {
            positions[i] = -halfLength;
            positions[i + 1] = randomInRange(-halfDiameter, halfDiameter);
            positions[i + 2] = randomInRange(-halfDiameter, halfDiameter);
          }
        }
        (state.particles.geometry.getAttribute('position') as THREE.BufferAttribute).needsUpdate =
          true;
      }

      renderer.render(scene, camera);
      if (!readyRef.current) {
        readyRef.current = true;
        setReady(true);
      }
    };
    state.frameId = requestAnimationFrame(animate);

    return () => {
      cancelAnimationFrame(state.frameId);
      observer.disconnect();
      controls.dispose();
      if (state.airship) disposeObject(state.airship);
      disposeObject(particles);
      disposeObject(tunnelFrame);
      grid.geometry.dispose();
      (grid.material as THREE.Material).dispose();
      renderer.dispose();
      if (renderer.domElement.parentElement === host) {
        host.removeChild(renderer.domElement);
      }
      stateRef.current = null;
    };
  }, []);

  useEffect(() => {
    const state = stateRef.current;
    if (!state) return;

    if (state.airship) {
      state.scene.remove(state.airship);
      disposeObject(state.airship);
    }

    let airship: THREE.Group;
    try {
      airship = buildAirship(design);
    } catch (error) {
      setViewError(
        error instanceof Error ? error.message : 'Could not build the 3D model.',
      );
      return;
    }
    state.airship = airship;
    state.scene.add(airship);

    const { length, diameter } = hullGeometry(design.volume, design.fineness);
    state.bounds = { length, diameter };

    const halfLength = length * 0.7;
    const halfDiameter = diameter * 0.9;
    const positions = state.particlePositions;
    for (let i = 0; i < positions.length; i += 3) {
      positions[i] = randomInRange(-halfLength, halfLength);
      positions[i + 1] = randomInRange(-halfDiameter, halfDiameter);
      positions[i + 2] = randomInRange(-halfDiameter, halfDiameter);
    }
    (state.particles.geometry.getAttribute('position') as THREE.BufferAttribute).needsUpdate =
      true;
    state.particleMaterial.size = Math.max(0.25, length * 0.004);

    if (state.tunnelFrame) {
      state.scene.remove(state.tunnelFrame);
      disposeObject(state.tunnelFrame);
      const frame = new THREE.LineSegments(
        new THREE.EdgesGeometry(
          new THREE.BoxGeometry(length * 1.5, diameter * 2, diameter * 2),
        ),
        new THREE.LineBasicMaterial({
          color: '#2b6f8f',
          transparent: true,
          opacity: 0.45,
        }),
      );
      frame.visible = propsRef.current.mode === 'tunnel';
      state.tunnelFrame = frame;
      state.scene.add(frame);
    }

    state.grid.position.y = -Math.max(20, diameter * 1.1);
    state.scene.fog = new THREE.Fog('#07111f', length * 1.2, length * 7);
    state.controls.minDistance = Math.max(8, length * 0.25);
    state.controls.maxDistance = Math.max(200, length * 6);

    if (!state.initialized) {
      state.camera.position.set(length * 0.85, length * 0.35, length * 0.85);
      state.controls.target.set(0, 0, 0);
      state.controls.update();
      state.initialized = true;
    }
  }, [design]);

  return (
    <>
      <div className="airship-view" ref={hostRef} aria-label="3D airship viewport" />
      {!ready && !viewError ? (
        <div className="view-state">Initialising 3D view…</div>
      ) : null}
      {viewError ? (
        <div className="view-state view-error">
          <strong>3D view unavailable</strong>
          <span>{viewError}</span>
        </div>
      ) : null}
    </>
  );
}
