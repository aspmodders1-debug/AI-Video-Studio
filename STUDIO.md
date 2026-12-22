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
