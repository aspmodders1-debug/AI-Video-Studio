import speak from 'espeak-ng';
import fs from 'node:fs';
const app=await speak({arguments:['-v',process.env.VIDEO_LANG==='en'?'en-us':'hi','-s','145','-w','out.wav',process.argv[2]]});
fs.writeFileSync(process.argv[3],app.FS.readFile('out.wav'));
