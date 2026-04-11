'use client';

import { useState, useRef } from 'react';
import ThreeViewer from '@/components/ThreeViewer';

export default function Home() {
  const [images, setImages] = useState<File[]>([]);
  const [previews, setPreviews] = useState<string[]>([]);
  const [spec, setSpec] = useState<string>('');
  const [status, setStatus] = useState<'idle' | 'analyzing' | 'generating' | 'success' | 'error'>('idle');
  const [error, setError] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [apiKey, setApiKey] = useState<string>('');
  const [stlData, setStlData] = useState<string | null>(null);
  const [objData, setObjData] = useState<{data: string, name: string} | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const onFilesSelect = (files: File[]) => {
    const newFiles = [...images, ...files].slice(0, 5); 
    setImages(newFiles);
    setPreviews(newFiles.map(file => URL.createObjectURL(file)));
    setStatus('idle');
    setSpec('');
    setStlData(null);
    setObjData(null);
  };

  const clearAll = () => {
    setImages([]);
    setPreviews([]);
    setSpec('');
    setStlData(null);
    setObjData(null);
    setStatus('idle');
    setError(null);
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    if (files.length > 0) onFilesSelect(files);
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') setIsDragging(true);
    else if (e.type === 'dragleave') setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
    const files = Array.from(e.dataTransfer.files).filter(f => f.type.startsWith('image/'));
    if (files.length > 0) onFilesSelect(files);
  };

  const removeImage = (index: number) => {
    const newImages = images.filter((_, i) => i !== index);
    const newPreviews = previews.filter((_, i) => i !== index);
    setImages(newImages);
    setPreviews(newPreviews);
  };

  const analyzeImages = async () => {
    if (images.length === 0) return;
    setStatus('analyzing');
    setError(null);
    const formData = new FormData();
    images.forEach(img => formData.append('images', img));

    try {
      const res = await fetch('/api/analyze', {
        method: 'POST',
        body: formData,
        headers: apiKey ? { 'x-api-key': apiKey } : {},
      });
      const data = await res.json();
      if (data.error) throw new Error(data.details || data.error);
      setSpec(JSON.stringify(data, null, 2));
      setStatus('idle');
    } catch (err: any) {
      setError(err.message);
      setStatus('error');
    }
  };

  const downloadFile = (base64: string, filename: string, type: string) => {
    const binaryString = window.atob(base64);
    const bytes = new Uint8Array(binaryString.length);
    for (let i = 0; i < binaryString.length; i++) {
      bytes[i] = binaryString.charCodeAt(i);
    }
    const blob = new Blob([bytes], { type });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
  };

  const generateModel = async () => {
    if (!spec) return;
    setStatus('generating');
    setError(null);
    try {
      const res = await fetch('/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: spec,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.details || 'Generation failed');

      setStlData(data.stl);
      if (data.obj) setObjData({ data: data.obj, name: data.obj_filename });
      
      downloadFile(data.step, data.filename || 'component.step', 'application/step');
      setStatus('success');
    } catch (err: any) {
      setError(err.message);
      setStatus('error');
    }
  };

  return (
    <main className="container">
      <header style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h1 style={{ marginBottom: '0.5rem' }}>Image to 3D</h1>
        <p className="subtitle">High-precision mechanical modeling from multiple views</p>
      </header>

      <div className="grid-2">
        {/* Left Column: Upload & Gallery */}
        <section className="glass" style={{ padding: '2rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div>
            <label className="secondary-text" style={{ display: 'block', marginBottom: '0.5rem' }}>OpenAI/Gemini API Key</label>
            <input 
              type="password" className="glass" 
              style={{ width: '100%', padding: '0.75rem', color: 'white', border: '1px solid var(--glass-border)' }}
              placeholder="Analysis uses GPT-4o Vision..."
              value={apiKey} onChange={(e) => setApiKey(e.target.value)}
            />
          </div>

          <div
            className={`upload-zone ${isDragging ? 'dragging' : ''}`}
            onDragEnter={handleDrag} onDragLeave={handleDrag} onDragOver={handleDrag} onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            style={{ minHeight: '180px' }}
          >
            <div style={{ textAlign: 'center' }}>
              <div className="upload-icon">📸</div>
              <p>Drop images or click to browse</p>
              <p className="secondary-text" style={{ marginTop: '0.5rem' }}>Upload Front, Side, and Top views</p>
            </div>
            <input type="file" ref={fileInputRef} style={{ display: 'none' }} onChange={handleFileChange} accept="image/*" multiple />
          </div>

          {previews.length > 0 && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                <span className="secondary-text">{images.length} Image(s) Added</span>
                <button 
                  onClick={clearAll}
                  style={{ background: 'none', border: 'none', color: '#ef4444', cursor: 'pointer', fontSize: '0.875rem', textDecoration: 'underline' }}
                >
                  Clear All
                </button>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(80px, 1fr))', gap: '1rem' }}>
                {previews.map((src, i) => (
                  <div key={i} style={{ position: 'relative', aspectRatio: '1', border: '1px solid var(--glass-border)', borderRadius: '8px', overflow: 'hidden' }}>
                    <img src={src} style={{ width: '100%', height: '100%', objectFit: 'cover' }} alt="Preview" />
                    <button 
                      onClick={(e) => { e.stopPropagation(); removeImage(i); }}
                      style={{ position: 'absolute', top: '2px', right: '2px', background: 'rgba(0,0,0,0.5)', border: 'none', color: 'white', borderRadius: '50%', width: '20px', height: '20px', cursor: 'pointer', fontSize: '10px' }}
                    >✕</button>
                  </div>
                ))}
              </div>
            </div>
          )}

          <button 
            className="btn btn-primary" 
            disabled={images.length === 0 || status === 'analyzing'}
            onClick={analyzeImages}
          >
            {status === 'analyzing' ? 'Reconciling Viewpoints...' : `Extract Spec from ${images.length} View(s)`}
          </button>

          {error && <div style={{ color: '#ef4444', fontSize: '0.875rem' }}>Error: {error}</div>}
        </section>

        {/* Right Column: Spec & 3D Preview */}
        <section className="glass" style={{ padding: '2rem', display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
          <h3 className="secondary-text">Blueprint Specification (JSON)</h3>
          <textarea 
            className="spec-editor" value={spec} onChange={(e) => setSpec(e.target.value)}
            style={{ height: '120px' }} placeholder="JSON spec will appear here..."
          />

          <div style={{ display: 'flex', gap: '1rem' }}>
            <button 
              className="btn btn-primary" style={{ flex: 1, background: 'var(--accent-color)' }}
              disabled={!spec || status === 'generating'}
              onClick={generateModel}
            >
              {status === 'generating' ? 'Generating...' : 'Generate 3D'}
            </button>
            {objData && (
              <button 
                className="btn glass" 
                style={{ flex: 1, color: 'white' }}
                onClick={() => downloadFile(objData.data, objData.name, 'application/octet-stream')}
              >
                Download OBJ
              </button>
            )}
          </div>

          <div style={{ flex: 1, minHeight: '320px', background: '#000', borderRadius: '12px', border: '1px solid var(--glass-border)', position: 'relative', overflow: 'hidden' }}>
            {stlData ? <ThreeViewer stlData={stlData} /> : (
              <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: 0.3 }}>
                <p>3D Preview Area</p>
              </div>
            )}
          </div>
        </section>
      </div>
    </main>
  );
}
