import { NextRequest, NextResponse } from 'next/server';
import OpenAI from 'openai';

export async function POST(req: NextRequest) {
  const apiKey = process.env.OPENAI_API_KEY || req.headers.get('x-api-key');
  
  if (!apiKey) {
    return NextResponse.json({ error: 'API Key is required' }, { status: 401 });
  }

  try {
    const formData = await req.formData();
    const images = formData.getAll('images') as File[];
    
    if (!images || images.length === 0) {
      return NextResponse.json({ error: 'At least one image is required' }, { status: 400 });
    }

    const openai = new OpenAI({ apiKey });

    // 1. Prepare all images for OpenAI
    const imageContentBlocks = await Promise.all(images.map(async (image) => {
      const imageData = await image.arrayBuffer();
      const base64Image = Buffer.from(imageData).toString('base64');
      return {
        type: "image_url" as const,
        image_url: {
          url: `data:${image.type};base64,${base64Image}`,
        },
      };
    }));

    const prompt = `
      You are an expert Mechanical Engineer and 3D Modeler. 
      Analyze the provided image(s) of a component. If multiple images are provided, they represent different viewpoints (Front, Side, Top, ISO) of the SAME component.
      
      Your goal is to reconcile all visual information into a single, accurate 3D specification.
      
      Extract all available mechanical dimensions into a structured JSON format.
      
      Return ONLY a JSON object with the following schema:
      {
        "length": number, // Main body length (X)
        "width": number,  // Main body width (Y)
        "height": number, // Main body height (Z) - Overall height including features
        "total_length": number, // Max length including flanges or mounting ears
        "flange_thickness": number, // Thickness of the base flange (default 3.0 if unclear)
        "holes": [
          { "center": [x, y], "diameter": number, "depth": number | null }
        ],
        "ribs": { "width": number, "pitch": number, "depth": number },
        "wires": [
          { "path": [[x, y, z], [x, y, z], ...] }
        ]
      }
      
      Assumptions & Rules:
      - Use metric units (mm).
      - If dimensions are inconsistent between views, prioritize the clearest View/Photo.
      - Body center (X=0, Y=0) should be the center of the main volume.
      - Height (Z) starts from Z=0 (bottom of flange).
      - If features (wires/ribs) are not present, omit those keys or return empty.
      
      Return strictly JSON. No markdown.
    `;

    const response = await openai.chat.completions.create({
      model: "gpt-4o",
      messages: [
        {
          role: "user",
          content: [
            { type: "text", text: prompt },
            ...imageContentBlocks
          ],
        },
      ],
      response_format: { type: "json_object" },
    });

    const resultText = response.choices[0].message.content;
    if (!resultText) throw new Error("No response from OpenAI");

    const spec = JSON.parse(resultText);

    return NextResponse.json(spec);
  } catch (error: any) {
    console.error('Analysis error:', error);
    return NextResponse.json({ error: 'Failed to analyze images', details: error.message }, { status: 500 });
  }
}
