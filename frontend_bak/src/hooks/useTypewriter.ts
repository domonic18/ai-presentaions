import { useEffect, useState } from "react";

export const useTypewriter = (
  text: string,
  speed: number = 50,
  enabled: boolean = true
) => {
  const [displayText, setDisplayText] = useState("");
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    if (!enabled || !text) {
      setDisplayText(text);
      return;
    }

    if (currentIndex < text.length) {
      const timeout = setTimeout(() => {
        setDisplayText(text.slice(0, currentIndex + 1));
        setCurrentIndex(currentIndex + 1);
      }, speed);

      return () => clearTimeout(timeout);
    }
  }, [text, currentIndex, speed, enabled]);

  useEffect(() => {
    if (text !== displayText && enabled) {
      setCurrentIndex(0);
      setDisplayText("");
    } else if (!enabled) {
      setDisplayText(text);
    }
  }, [text, enabled, displayText]);

  return { displayText };
};
