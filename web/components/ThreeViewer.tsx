'use client';

import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

interface ThreeViewerProps {
  stlData: string; // Base64 encoded STL
}

export default function ThreeViewer({ stlData }: ThreeViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!containerRef.current || !stlData) return;

    // 1. Setup Scene
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0a0a0b); // Slightly darker for contrast

    // 2. Setup Camera
    const camera = new THREE.PerspectiveCamera(
      45,
      containerRef.current.clientWidth / containerRef.current.clientHeight,
      0.1,
      2000
    );
    camera.position.set(100, 100, 100);

    // 3. Setup Renderer
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(containerRef.current.clientWidth, containerRef.current.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    containerRef.current.innerHTML = '';
    containerRef.current.appendChild(renderer.domElement);

    // 4. Setup Lighting (Enhanced for CAD surfaces)
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.4);
    scene.add(ambientLight);

    const hemiLight = new THREE.HemisphereLight(0xffffff, 0x444444, 0.6);
    hemiLight.position.set(0, 200, 0);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
    dirLight.position.set(100, 200, 100);
    dirLight.castShadow = true;
    scene.add(dirLight);

    // 5. Load & Parse STL
    const loader = new STLLoader();
    const binaryData = atob(stlData);
    const bytes = new Uint8Array(binaryData.length);
    for (let i = 0; i < binaryData.length; i++) {
      bytes[i] = binaryData.charCodeAt(i);
    }
    
    const geometry = loader.parse(bytes.buffer);
    geometry.computeVertexNormals(); // Ensure smooth shading

    // Material with better surface definition
    const material = new THREE.MeshStandardMaterial({
      color: 0x3b82f6,      // Vibrant Blue
      metalness: 0.6,       // Metallic look
      roughness: 0.4,       // Subtle reflections
      flatShading: false,   // Smooth surface
    });
    
    const mesh = new THREE.Mesh(geometry, material);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    
    // Center the model
    geometry.computeBoundingBox();
    const center = new THREE.Vector3();
    geometry.boundingBox?.getCenter(center);
    mesh.position.sub(center);
    
    scene.add(mesh);

    // 6. Add Edge Lines (Crucial for seeing curves/geometry)
    const edges = new THREE.EdgesGeometry(geometry);
    const edgeMaterial = new THREE.LineBasicMaterial({ 
      color: 0xffffff, 
      transparent: true, 
      opacity: 0.25 
    });
    const line = new THREE.LineSegments(edges, edgeMaterial);
    line.position.copy(mesh.position);
    scene.add(line);

    // 7. Grid & Helpers
    const grid = new THREE.GridHelper(400, 40, 0x333333, 0x1a1a1a);
    grid.position.y = -sizeOf(geometry).y / 2 - 10;
    scene.add(grid);

    // 8. Setup Controls
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;

    // Adjust camera to fit the object
    const bBox = new THREE.Box3().setFromObject(mesh);
    const size = bBox.getSize(new THREE.Vector3());
    const maxDim = Math.max(size.x, size.y, size.z);
    camera.position.set(maxDim * 1.5, maxDim * 1.5, maxDim * 1.5);
    camera.lookAt(0, 0, 0);

    // Helper to get size
    function sizeOf(geo: THREE.BufferGeometry) {
      geo.computeBoundingBox();
      const res = new THREE.Vector3();
      geo.boundingBox?.getSize(res);
      return res;
    }

    // 9. Animation Loop
    let animationFrameId: number;
    const animate = () => {
      animationFrameId = requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    };
    animate();

    // 10. Handle Resize
    const handleResize = () => {
      if (!containerRef.current) return;
      const width = containerRef.current.clientWidth;
      const height = containerRef.current.clientHeight;
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      renderer.setSize(width, height);
    };
    window.addEventListener('resize', handleResize);

    // Cleanup
    return () => {
      window.removeEventListener('resize', handleResize);
      cancelAnimationFrame(animationFrameId);
      renderer.dispose();
      geometry.dispose();
      material.dispose();
      edges.dispose();
      edgeMaterial.dispose();
    };
  }, [stlData]);

  return <div ref={containerRef} style={{ width: '100%', height: '100%', borderRadius: '12px', overflow: 'hidden' }} />;
}
