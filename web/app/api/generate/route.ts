import { NextRequest, NextResponse } from 'next/server';
import { spawn } from 'child_process';
import path from 'path';
import fs from 'fs';
import { v4 as uuidv4 } from 'uuid';

export async function POST(req: NextRequest) {
  const requestId = uuidv4();
  const tempDir = path.join(process.cwd(), 'temp');
  const outputPath = path.join(tempDir, `${requestId}.step`);
  const stlPath = path.join(tempDir, `${requestId}.stl`);
  const objPath = path.join(tempDir, `${requestId}.obj`);
  
  try {
    const spec = await req.json();
    
    if (!fs.existsSync(tempDir)) {
      fs.mkdirSync(tempDir);
    }
    
    const scriptPath = path.join(process.cwd(), 'scripts', 'generator_service.py');
    const specStr = JSON.stringify(spec);
    
    return new Promise<NextResult>((resolve) => {
      const pythonProcess = spawn('python3', [scriptPath, specStr, outputPath]);
      
      let stderr = '';
      pythonProcess.stderr.on('data', (data) => {
        stderr += data.toString();
      });
      
      pythonProcess.on('close', (code) => {
        try {
          if (code !== 0) {
            console.error(`Generator failed: ${stderr}`);
            return resolve(NextResponse.json({ 
              error: 'Generation failed', 
              details: stderr || 'Unknown Python error' 
            }, { status: 500 }));
          }
          
          if (!fs.existsSync(outputPath)) {
            return resolve(NextResponse.json({ error: 'STEP file was not created' }, { status: 500 }));
          }

          const stepBuffer = fs.readFileSync(outputPath);
          
          let stlBase64: string | null = null;
          if (fs.existsSync(stlPath)) {
            stlBase64 = fs.readFileSync(stlPath).toString('base64');
          }

          let objBase64: string | null = null;
          if (fs.existsSync(objPath)) {
            objBase64 = fs.readFileSync(objPath).toString('base64');
          }

          resolve(NextResponse.json({
            step: stepBuffer.toString('base64'),
            stl: stlBase64,
            obj: objBase64,
            filename: `module_${requestId}.step`,
            obj_filename: `module_${requestId}.obj`
          }, { status: 200 }));

        } catch (innerError: any) {
          resolve(NextResponse.json({ error: 'Failed to process output', details: innerError.message }, { status: 500 }));
        } finally {
          // Cleanup
          [outputPath, stlPath, objPath].forEach(p => {
            if (fs.existsSync(p)) fs.unlinkSync(p);
          });
        }
      });
    });
  } catch (error: any) {
    return NextResponse.json({ error: 'Server error', details: error.message }, { status: 500 });
  }
}

type NextResult = Awaited<ReturnType<typeof NextResponse.json>> | NextResponse;
