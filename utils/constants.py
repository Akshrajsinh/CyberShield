# Central place for game-balance / static constants used across the app.

DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced", "Expert"]

MISSION_CATEGORIES = [
    "Phishing Detection", "Fake Website Identification", "Password Security",
    "Social Engineering", "Malware Basics", "Ransomware", "OTP Fraud",
    "UPI Scams", "Cryptocurrency Scams", "QR Code Fraud", "Wi-Fi Attacks",
    "Email Spoofing", "Digital Forensics", "Safe Online Behaviour",
]

STAR_THRESHOLDS = {  # accuracy % -> stars
    90: 3,
    70: 2,
    40: 1,
    0: 0,
}


def stars_for_accuracy(accuracy):
    for threshold in sorted(STAR_THRESHOLDS.keys(), reverse=True):
        if accuracy >= threshold:
            return STAR_THRESHOLDS[threshold]
    return 0
