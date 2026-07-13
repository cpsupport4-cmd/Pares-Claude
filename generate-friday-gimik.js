const { GoogleGenAI } = require('@google/genai');
const fs = require('fs');
const path = require('path');

require('dotenv').config();

const apiKey = process.env.GEMINI_API_KEY;
if (!apiKey) { console.error('No GEMINI_API_KEY found in .env'); process.exit(1); }

const ai = new GoogleGenAI({ apiKey });

const prompt = `
A vibrant, high-quality vertical Instagram social post photo (4:5 / portrait) for a Filipino restaurant called "Pares" in Clark Freeport Zone, Pampanga.

Scene — Friday night "gimik" (night out) energy with an after-work, reward-yourself mood:
- A barkada (Filipino group of friends, 4-6 people, mix of men and women, 20s-30s) gathered around a full table, laughing and toasting together
- It is the end of the work week — some are loosened up after work, a couple of them still in smart-casual office-ish clothes with sleeves rolled up, jackets off — the feeling of freedom and reward after a long week
- On the table: steaming bowls of Filipino beef pares (rich brown braised beef broth), garlic fried rice, and a few bottles of cold beer with frosty condensation — the after-Friday-drinks vibe, but food is clearly the hero
- Hands reaching in, clinking beer bottles, sharing food family-style — warmth, community, togetherness
- Lively, packed restaurant atmosphere in the background — other tables occupied, motion and life visible

Photography style:
- Warm, golden restaurant lighting, cozy and inviting
- Authentic candid documentary feel, not staged stock photo
- Rich color, steam rising from the pares bowls, condensation on the beer
- Dark, moody background that makes the warm food and faces pop
- Shallow depth of field, the group and food in sharp focus
- Instagram-ready, no text, no logos, no watermark, no placeholder graphics — just a real, beautiful photographic scene
`;

async function generate() {
  console.log('Generating Friday Gimik image with Gemini...');

  const outDir = path.join(__dirname, 'assets', 'friday-gimik');
  if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });

  try {
    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash-image',
      contents: prompt,
      config: { responseModalities: ['IMAGE'] },
    });

    let saved = false;
    for (const part of response.candidates[0].content.parts) {
      if (part.inlineData) {
        const imgBuffer = Buffer.from(part.inlineData.data, 'base64');
        const outPath = path.join(outDir, 'gimik-friday-barkada.png');
        fs.writeFileSync(outPath, imgBuffer);
        console.log(`\nImage saved to: ${outPath}`);
        saved = true;
        break;
      }
    }
    if (!saved) {
      const text = response.candidates[0].content.parts.find(p => p.text);
      console.error('No image in response. Model said:', text?.text || '(no text)');
      process.exit(1);
    }
  } catch (err) {
    console.error('Generation failed:', err.message || err);
    process.exit(1);
  }
}

generate();
