"use client";
import { useEffect, useState } from "react";
const te = {
  "Welcome back": "మళ్లీ స్వాగతం",
  "Create a student account": "విద్యార్థి ఖాతాను సృష్టించండి",
  "Recover your account": "మీ ఖాతాను తిరిగి పొందండి",
  "Set a new password": "కొత్త పాస్‌వర్డ్‌ను సెట్ చేయండి",
  "Change your password": "మీ పాస్‌వర్డ్‌ను మార్చండి",
  "Current password": "ప్రస్తుత పాస్‌వర్డ్",
  "New password": "కొత్త పాస్‌వర్డ్",
  "Confirm password": "పాస్‌వర్డ్‌ను నిర్ధారించండి",
  Password: "పాస్‌వర్డ్",
  "Sign in with your campus account.": "మీ కళాశాల ఖాతాతో సైన్ ఇన్ చేయండి.",
  "Email or registration number": "ఈమెయిల్ లేదా రిజిస్ట్రేషన్ నంబర్",
  "Remember me": "నన్ను గుర్తుంచుకో",
  "Forgot password?": "పాస్‌వర్డ్ మర్చిపోయారా?",
  "Sign in ↗": "సైన్ ఇన్ ↗",
  "Create account": "ఖాతా సృష్టించండి",
  "Update password": "పాస్‌వర్డ్ మార్చండి",
  "Send reset link": "రీసెట్ లింక్ పంపండి",
  "Back to sign in": "సైన్ ఇన్ పేజీకి తిరిగి వెళ్ళండి",
  "Enter the identifier linked to your college account.":
    "మీ కళాశాల ఖాతాకు సంబంధించిన ఈమెయిల్ లేదా రోల్ నంబర్ నమోదు చేయండి.",
  "Use the details on your college record.": "మీ కళాశాల రికార్డులోని వివరాలను ఉపయోగించండి.",
  "Full name": "పూర్తి పేరు",
  "Registration number": "రిజిస్ట్రేషన్ నంబర్",
  College: "కళాశాల",
  Department: "విభాగం",
  Course: "కోర్సు",
  "Class / section (optional)": "తరగతి / సెక్షన్ (ఐచ్ఛికం)",
  "Phone number": "ఫోన్ నంబర్",
  "Campus email": "కళాశాల ఈమెయిల్",
  Show: "చూపించు",
  Hide: "దాచు",
  "Caps Lock is on": "క్యాప్స్ లాక్ ఆన్‌లో ఉంది",
  "Please wait…": "వేచి ఉండండి…",
  "Use at least eight characters, an uppercase letter, a lowercase letter and a number.":
    "కనీసం ఎనిమిది అక్షరాలు, ఒక పెద్ద అక్షరం, ఒక చిన్న అక్షరం మరియు ఒక సంఖ్యను ఉపయోగించండి.",
};
export function useLanguage() {
  const [language, set] = useState("en");
  useEffect(() => {
    const read = () => {
      const lang = localStorage.getItem("campus-lang") || "en";
      document.documentElement.lang = lang;
      set(lang);
    };
    read();
    window.addEventListener("campus-language", read);
    return () => window.removeEventListener("campus-language", read);
  }, []);
  return {
    tr: (text) => (language === "te" ? te[text] || text : text),
    language,
    toggle: () => {
      localStorage.setItem("campus-lang", language === "en" ? "te" : "en");
      window.dispatchEvent(new Event("campus-language"));
    },
  };
}
