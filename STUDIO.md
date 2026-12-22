# हिंदी वीडियो स्टूडियो

GitHub Actions में Video Studio → Run workflow खोलें। खाली इनपुट से script.txt का नमूना चलता है। अपनी स्क्रिप्ट में हर लाइन पर एक छोटा वाक्य रखें। विषय भरने पर GitHub Models से छह वाक्यों की कहानी माँगी जाती है। इसके लिए Models की अनुमति और बचा हुआ कोटा चाहिए। विफल होने पर विषय खाली छोड़कर अपनी स्क्रिप्ट इस्तेमाल करें।

Raw Footage में रखे ऑडियो का फ़ाइल नाम देने पर Whisper उसके कैप्शन बनाता है। ऑडियो को प्राथमिकता मिलती है। Edge चुनने पर टेक्स्ट Microsoft को भेजा जाता है। डिफ़ॉल्ट आवाज़ ऑफ़लाइन eSpeak NG है।

रन पूरा होने पर Artifacts से video डाउनलोड करें। यह तीन दिन तक उपलब्ध रहता है। निजी सामग्री के लिए रिपॉज़िटरी निजी रखें। रन करने पर GitHub Actions का समय खर्च होता है।

Ubuntu पर Node 24, Python 3.12, Chrome, ffmpeg और fonts-noto-core के साथ npm ci और pip install -r requirements.txt चलाएँ। फिर python reel.py चलाएँ। आउटपुट Export/reel.mp4 है।
