import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { injectBumpSphereMask } from '../src/three/flightScene';

function makeShader() {
  return {
    vertexShader: 'void main() {\n#include <common>\n#include <begin_vertex>\n}',
    fragmentShader: 'void main() {\n#include <common>\n#include <normal_fragment_maps>\n}',
    uniforms: {} as Record<string, THREE.IUniform>,
  };
}

describe('near-observer bump mask', () => {
  it('passes world position to the fragment stage', () => {
    const shader = makeShader();
    injectBumpSphereMask(shader, new THREE.Vector3(), 260);
    expect(shader.vertexShader).toContain('varying vec3 vBumpWorldPos;');
    expect(shader.vertexShader).toContain(
      'vBumpWorldPos = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;',
    );
    expect(shader.fragmentShader).toContain('varying vec3 vBumpWorldPos;');
  });

  it('multiplies the bump perturbation by a spherical falloff', () => {
    const shader = makeShader();
    injectBumpSphereMask(shader, new THREE.Vector3(), 260);
    expect(shader.fragmentShader).toContain('uniform vec3 uBumpCenter;');
    expect(shader.fragmentShader).toContain('uniform float uBumpRadius;');
    expect(shader.fragmentShader).toContain(
      'smoothstep( uBumpRadius * 0.55, uBumpRadius, distance( vBumpWorldPos, uBumpCenter ) )',
    );
    // The unmasked bump must be gone, or the whole terrain would still bump.
    expect(shader.fragmentShader).not.toContain(
      'perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection )',
    );
  });

  it('shares the observer position through the uniform', () => {
    const shader = makeShader();
    const center = new THREE.Vector3(12, 34, 56);
    injectBumpSphereMask(shader, center, 260);
    expect(shader.uniforms.uBumpCenter.value).toBe(center);
    expect(shader.uniforms.uBumpRadius.value).toBe(260);
  });
});
