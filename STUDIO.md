# हिंदी वीडियो स्टूडियो

GitHub Actions में Video Studio → Run workflow खोलें। खाली इनपुट से script.txt का नमूना चलता है। अपनी स्क्रिप्ट में हर लाइन पर एक छोटा वाक्य रखें। विषय भरने पर GitHub Models से छह वाक्यों की कहानी माँगी जाती है। इसके लिए Models की अनुमति और बचा हुआ कोटा चाहिए। विफल होने पर विषय खाली छोड़कर अपनी स्क्रिप्ट इस्तेमाल करें।

Raw Footage में रखे ऑडियो का फ़ाइल नाम देने पर Whisper उसके कैप्शन बनाता है। ऑडियो को प्राथमिकता मिलती है। Edge चुनने पर टेक्स्ट Microsoft को भेजा जाता है। डिफ़ॉल्ट आवाज़ ऑफ़लाइन eSpeak NG है।

रन पूरा होने पर Artifacts से video डाउनलोड करें। यह तीन दिन तक उपलब्ध रहता है। निजी सामग्री के लिए रिपॉज़िटरी निजी रखें। रन करने पर GitHub Actions का समय खर्च होता है।

Ubuntu पर Node 24, Python 3.12, Chrome, ffmpeg और fonts-noto-core के साथ npm ci और pip install -r requirements.txt चलाएँ। फिर python reel.py चलाएँ। आउटपुट Export/reel.mp4 है।

## Hindi / English
Actions → Video Studio → Run workflow में Language चुनें। Hindi डिफ़ॉल्ट है। English चुनने पर अंग्रेज़ी कहानी, आवाज़ और SRT मिलते हैं। विषय खाली रखने पर क्रमशः script.txt या script.en.txt चलता है। अपनी रिकॉर्डिंग देने पर उसी की भाषा और आवाज़ बनी रहती है। अनुवाद या डबिंग अपने आप नहीं होती।

Graphics में पुराना समुद्र टेम्पलेट है। Wide (1920×1080) या vertical (1080×1920) के लिए अपने अधिकार वाले MP4 शॉट Raw Footage में 01.mp4, 02.mp4 जैसे नाम से रखें। हर लाइन पर अगला शॉट चलेगा। मूल क्लिप की आवाज़ हटती है। सार्वजनिक रिपॉज़िटरी में निजी फ़ुटेज न डालें। वीडियो और SRT एक साथ video artifact में मिलेंगे।

## Anime
Actions → Video Studio → Run workflow में anime-vertical या anime-wide चुनें। बिना फुटेज के 24 fps पर 2D कार्टून बनता है। अपनी भाषा चुनें। script में अपनी कहानी की लाइनें | से अलग करें या केवल topic दें। उदाहरण के लिए

शाम को तारा जंगल में दौड़ी। | पहाड़ पर उसे रोशनी दिखी। | उसका दोस्त मुस्कुराया।

Audio takes priority over script, then topic, then the sample. A topic uses GitHub Models to write narration and shot directions. Script mode needs no AI service and matches Hindi or English keywords. Use short sentences. Keep private material out of public workflow inputs and artifacts. Outputs include the MP4, subtitles and storyboard.json. Storyboard fields describe the available locations and gestures. The renderer creates one traveler and an optional companion with a consistent look per script. It cannot represent arbitrary objects, actions or exact likenesses.

## Cinematic GPU mode
[Google Colab में खोलें](https://colab.research.google.com/github/aspmodders1-debug/AI-Video-Studio/blob/main/gpu/Studio.ipynb)

1. मोबाइल पर Google से साइन इन करें। Runtime → Change runtime type में उपलब्ध GPU चुनें। फ्री GPU की उपलब्धता और मेमोरी तय नहीं हैं।
2. Preview में एक लाइन की कहानी डालें। Hindi या English चुनें। Hero में किरदार का हुलिया और Visuals में उस दृश्य का छोटा अंग्रेज़ी विवरण दें। Runtime → Run all चलाएँ।
3. चित्र पसंद आए तो उसी सेशन में Movie चुनें और दोबारा Run all चलाएँ। कई शॉट के लिए कहानी और Visuals दोनों में | लगाकर क्रम से लाइनें अलग करें। हर लाइन 2–5 सेकंड की रखें। हिंदी स्क्रिप्ट से कुछ स्थान और क्रियाएँ पहचानी जाती हैं। बारीक विवरण के लिए अंग्रेज़ी Visuals लिखें।
4. अंतिम सेल से MP4 और SRT डाउनलोड करें। फ़ाइलें अपने आप GitHub या Drive में नहीं जातीं। सेशन बंद होने पर डाउनलोड किए गए मॉडल और अधूरे शॉट मिट सकते हैं।

The notebook runs the studio narrator and timing code, then a private ComfyUI queue on loopback. It uses [Animagine XL 3.1](https://huggingface.co/cagliostrolab/animagine-xl-3.1) for each initial frame and [Wan 2.1 I2V 14B FP8](https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged) for movement. Review the model licenses before publishing. No user API token is needed for these public weights. Allow at least 40 GB free disk for Movie plus room for packages. Downloads occur on the runtime. A free T4 session may run out of RAM or time even in low-VRAM mode. Preview uses just the 6.94 GB checkpoint. If Movie fails, keep the preview or use the existing lightweight GitHub Actions renderer. The GitHub runner does not provide the GPU.

The starting image is 704×1216 or landscape. Wan renders 17–81 frames at 368×640 or landscape per line. FFmpeg matches each clip to the voice and scales to 1080p. Character descriptions and seed are shared across shots. Identity, lip sync and exact action are not guaranteed. No custom nodes, paid services, public tunnels or reference uploads are required.

For a CPU-only check run python -m unittest gpu.test_pipeline from the repository root with FFmpeg installed. Tests simulate generated images and exercise the real video assembly.

### GPU diagnostics
The notebook starts a short local ComfyUI check before fetching model weights. It verifies four graph layouts against the installed node definitions and processes a small test image. This check does not measure model inference quality or guarantee enough VRAM. The Studio pipeline checks workflow runs that test on CPU plus Hindi and English narration and synthetic video assembly. For the full GPU test, run Preview then Movie in a Colab GPU session. Use one short sentence first. If resources run out, download your preview before closing the session. Re-running can resume partial model files in the same session. A hash mismatch stops the render and identifies the invalid file.
