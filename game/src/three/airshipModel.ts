import * as THREE from 'three';
import { hullGeometry } from '../physics';
import type { AirshipDesign } from '../types';

const HULL_COLOR = '#c9d6e3';
const ACCENT_COLOR = '#4cc9f0';
const DARK_COLOR = '#0d1b2a';
const GLASS_COLOR = '#07131f';

function enginePositions(
  count: number,
  length: number,
  diameter: number,
): THREE.Vector3[] {
  const positions: THREE.Vector3[] = [];
  const pairs = Math.floor(count / 2);
  // Hull radius at an axial station: anything closer to the axis than this
  // is inside the envelope and therefore invisible.
  const hullRadiusAt = (x: number) => {
    const t = Math.min(1, Math.max(0, (x + length / 2) / length));
    return (diameter / 2) * Math.sqrt(Math.max(0, 1 - (2 * t - 1) ** 2));
  };
  for (let i = 0; i < pairs; i += 1) {
    const spread = pairs > 1 ? (i - (pairs - 1) / 2) * length * 0.18 : 0;
    const x = length * 0.02 + spread;
    // Engine cars on the lower flanks, clear of the envelope.
    const side = hullRadiusAt(x) + diameter * 0.16;
    positions.push(new THREE.Vector3(x, -diameter * 0.18, side));
    positions.push(new THREE.Vector3(x, -diameter * 0.18, -side));
  }
  if (count % 2 === 1) {
    const x = -length * 0.28;
    positions.push(new THREE.Vector3(x, -(hullRadiusAt(x) + diameter * 0.16), 0));
  }
  return positions;
}

function finGeometry(
  areaPerFin: number,
  length: number,
  diameter: number,
): THREE.ExtrudeGeometry {
  const finHeight = Math.sqrt(Math.max(areaPerFin, 1) * 1.2);
  const root = Math.min(length * 0.18, finHeight * 1.15);
  const tip = root * 0.55;
  const shape = new THREE.Shape();
  shape.moveTo(0, 0);
  shape.lineTo(root, 0);
  shape.lineTo(tip, finHeight);
  shape.lineTo(0, finHeight * 0.95);
  shape.closePath();
  const depth = Math.max(0.12, diameter * 0.008);
  return new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: false,
    steps: 1,
  });
}

export function buildAirship(design: AirshipDesign): THREE.Group {
  const { length, diameter } = hullGeometry(design.volume, design.fineness);
  const group = new THREE.Group();
  group.name = 'airship';

  const hullMaterial = new THREE.MeshStandardMaterial({
    color: HULL_COLOR,
    metalness: 0.55,
    roughness: 0.35,
  });
  const accentMaterial = new THREE.MeshStandardMaterial({
    color: ACCENT_COLOR,
    metalness: 0.4,
    roughness: 0.28,
    emissive: '#0b3b4a',
    emissiveIntensity: 0.45,
  });
  const darkMaterial = new THREE.MeshStandardMaterial({
    color: DARK_COLOR,
    metalness: 0.7,
    roughness: 0.4,
  });
  const glassMaterial = new THREE.MeshStandardMaterial({
    color: GLASS_COLOR,
    metalness: 0.9,
    roughness: 0.15,
    emissive: '#0a2a3a',
    emissiveIntensity: 0.8,
  });
  const propellerMaterial = new THREE.MeshStandardMaterial({
    color: '#22303a',
    metalness: 0.5,
    roughness: 0.45,
  });

  const points: THREE.Vector2[] = [];
  const segments = 72;
  for (let i = 0; i <= segments; i += 1) {
    const t = i / segments;
    // Exact prolate-spheroid profile, matching hullGeometry() in physics.ts.
    const radius = (diameter / 2) * Math.sqrt(Math.max(0, 1 - (2 * t - 1) ** 2));
    const axial = -length / 2 + length * t;
    points.push(new THREE.Vector2(Math.max(radius, 0.02), axial));
  }

  const hullGeometry3D = new THREE.LatheGeometry(points, 56);
  hullGeometry3D.rotateZ(Math.PI / 2);
  const hull = new THREE.Mesh(hullGeometry3D, hullMaterial);
  group.add(hull);

  const wire = new THREE.Mesh(
    hullGeometry3D,
    new THREE.MeshBasicMaterial({
      color: '#7dd3fc',
      wireframe: true,
      transparent: true,
      opacity: 0.07,
    }),
  );
  group.add(wire);

  const finAreaPer = design.finArea / 4;
  const fins = finGeometry(finAreaPer, length, diameter);
  for (let i = 0; i < 4; i += 1) {
    const pivot = new THREE.Group();
    pivot.rotation.x = (i * Math.PI) / 2;
    const fin = new THREE.Mesh(fins, hullMaterial);
    fin.position.set(-length * 0.43, 0, 0);
    pivot.add(fin);
    group.add(pivot);
  }

  const gondolaLength = Math.max(length * 0.12, 8);
  // Matches the gondola frontal-area width used in the drag budget (physics.ts).
  const gondolaWidth = Math.max(diameter * 0.32, 2.5);
  const gondolaGeometry = new THREE.CapsuleGeometry(
    gondolaWidth * 0.5,
    gondolaLength,
    8,
    18,
  );
  gondolaGeometry.rotateZ(Math.PI / 2);
  const gondola = new THREE.Mesh(gondolaGeometry, darkMaterial);
  gondola.position.set(length * 0.18, -diameter * 0.42, 0);
  group.add(gondola);

  const windowGeometry = new THREE.BoxGeometry(
    gondolaLength * 0.85,
    gondolaWidth * 0.12,
    gondolaWidth * 0.9,
  );
  const windows = new THREE.Mesh(windowGeometry, glassMaterial);
  windows.position.copy(gondola.position);
  windows.position.y += gondolaWidth * 0.15;
  group.add(windows);

  const propellers: THREE.Object3D[] = [];
  const enginePods: THREE.Object3D[] = [];
  for (const position of enginePositions(design.engineCount, length, diameter)) {
    const pod = new THREE.Group();
    // Vectored-thrust designs show an upward tilt in the hangar preview;
    // the flight loop drives it from the actual vector control.
    pod.rotation.z = design.vectoredThrust ? 0.65 : 0;
    enginePods.push(pod);
    const podGeometry = new THREE.CylinderGeometry(
      diameter * 0.035,
      diameter * 0.04,
      length * 0.045,
      14,
    );
    podGeometry.rotateZ(Math.PI / 2);
    pod.add(new THREE.Mesh(podGeometry, darkMaterial));

    const hub = new THREE.Mesh(
      new THREE.SphereGeometry(diameter * 0.014, 10, 10),
      accentMaterial,
    );
    hub.position.x = -length * 0.024;
    pod.add(hub);

    const propeller = new THREE.Group();
    propeller.position.x = -length * 0.03;
    const bladeGeometry = new THREE.BoxGeometry(
      diameter * 0.006,
      design.propDiameter * 0.45,
      design.propDiameter * 0.08,
    );
    const bladeA = new THREE.Mesh(bladeGeometry, propellerMaterial);
    const bladeB = new THREE.Mesh(bladeGeometry, propellerMaterial);
    bladeB.rotation.x = Math.PI / 2;
    propeller.add(bladeA, bladeB);
    propellers.push(propeller);
    pod.add(propeller);

    pod.position.copy(position);
    group.add(pod);

    // Mounting strut from the pod to the lower hull surface along the
    // radial direction, so the pod reads as attached.
    const t = Math.min(1, Math.max(0, (position.x + length / 2) / length));
    const hullRadius = (diameter / 2) * Math.sqrt(Math.max(0, 1 - (2 * t - 1) ** 2));
    const radial = Math.hypot(position.y, position.z) || 1;
    const hullPoint = new THREE.Vector3(
      position.x,
      (position.y / radial) * hullRadius,
      (position.z / radial) * hullRadius,
    );
    const strutStart = position.clone();
    const strutLength = strutStart.distanceTo(hullPoint);
    if (strutLength > 0.1) {
      const strut = new THREE.Mesh(
        new THREE.CylinderGeometry(
          diameter * 0.008,
          diameter * 0.008,
          strutLength,
          6,
        ),
        darkMaterial,
      );
      strut.position.copy(strutStart).add(hullPoint).multiplyScalar(0.5);
      strut.quaternion.setFromUnitVectors(
        new THREE.Vector3(0, 1, 0),
        hullPoint.clone().sub(strutStart).normalize(),
      );
      group.add(strut);
    }
  }

  group.userData.propellers = propellers;
  group.userData.enginePods = enginePods;
  group.userData.gondolaWidth = gondolaWidth;
  group.userData.dimensions = { length, diameter };
  return group;
}

export function disposeObject(root: THREE.Object3D): void {
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (mesh.geometry) mesh.geometry.dispose();
    const materials = Array.isArray(mesh.material)
      ? mesh.material
      : mesh.material
        ? [mesh.material]
        : [];
    materials.forEach((material) => material.dispose());
  });
}
