export type ExamplePrompt = {
  id: string;
  icon: string;
  title: {
    en: string;
    zh: string;
  };
  slides: number;
  lang: string;
  style: string;
  color: {
    background: string;
    color: string;
  };
};

const examplePrompts: ExamplePrompt[] = [
  {
    id: "ai-future",
    icon: "⚡",
    title: {
      en: "The Future of Artificial Intelligence in Engineering",
      zh: "人工智能在工程领域的未来",
    },
    slides: 12,
    lang: "zh",
    style: "professional",
    color: { background: "rgba(168, 85, 247, 0.1)", color: "#A855F7" },
  },
  {
    id: "sustainable-materials",
    icon: "🌍",
    title: {
      en: "Sustainable Materials for Construction Projects",
      zh: "建筑项目中的可持续材料",
    },
    slides: 15,
    lang: "en-US",
    style: "traditional",
    color: { background: "rgba(239, 68, 68, 0.1)", color: "#EF4444" },
  },
  {
    id: "project-management",
    icon: "🎯",
    title: {
      en: "Best Practices for Project Management in Engineering",
      zh: "工程项目管理的最佳实践",
    },
    slides: 10,
    lang: "en-US",
    style: "default",
    color: { background: "rgba(6, 182, 212, 0.1)", color: "#06B6D4" },
  },
  {
    id: "robotics",
    icon: "🤖",
    title: {
      en: "Advancements in Robotics and Automation",
      zh: "机器人技术和自动化的进展",
    },
    slides: 12,
    lang: "en-US",
    style: "professional",
    color: { background: "rgba(239, 68, 68, 0.1)", color: "#EF4444" },
  },
  {
    id: "renewable-energy",
    icon: "🌱",
    title: {
      en: "Innovations in Renewable Energy Technology",
      zh: "可再生能源技术创新",
    },
    slides: 15,
    lang: "en-US",
    style: "default",
    color: { background: "rgba(34, 197, 94, 0.1)", color: "#22C55E" },
  },
  {
    id: "cybersecurity",
    icon: "🔒",
    title: {
      en: "Cybersecurity Challenges in Engineering Systems",
      zh: "工程系统中的网络安全挑战",
    },
    slides: 10,
    lang: "en-US",
    style: "professional",
    color: { background: "rgba(59, 130, 246, 0.1)", color: "#3B82F6" },
  },
  {
    id: "smart-cities",
    icon: "🌆",
    title: {
      en: "Smart Cities: The Future of Urban Development",
      zh: "智慧城市：城市发展的未来",
    },
    slides: 12,
    lang: "en-US",
    style: "traditional",
    color: { background: "rgba(99, 102, 241, 0.1)", color: "#6366F1" },
  },
  {
    id: "quantum-computing",
    icon: "⚛️",
    title: {
      en: "Quantum Computing in Engineering Applications",
      zh: "量子计算在工程应用中的应用",
    },
    slides: 10,
    lang: "en-US",
    style: "professional",
    color: { background: "rgba(139, 92, 246, 0.1)", color: "#8B5CF6" },
  },
  {
    id: "biotech",
    icon: "🧬",
    title: {
      en: "Biotechnology Innovations in Engineering",
      zh: "工程领域的生物技术创新",
    },
    slides: 15,
    lang: "en-US",
    style: "default",
    color: { background: "rgba(16, 185, 129, 0.1)", color: "#10B981" },
  },
  {
    id: "space-tech",
    icon: "🚀",
    title: {
      en: "Space Technology and Engineering Challenges",
      zh: "太空技术和工程挑战",
    },
    slides: 12,
    lang: "en-US",
    style: "traditional",
    color: { background: "rgba(249, 115, 22, 0.1)", color: "#F97316" },
  },
  {
    id: "digital-twins",
    icon: "👥",
    title: {
      en: "Digital Twins in Modern Engineering",
      zh: "现代工程中的数字孪生技术",
    },
    slides: 10,
    lang: "en-US",
    style: "professional",
    color: { background: "rgba(236, 72, 153, 0.1)", color: "#EC4899" },
  },
  {
    id: "materials-science",
    icon: "⚗️",
    title: {
      en: "Advanced Materials Science Breakthroughs",
      zh: "先进材料科学的突破",
    },
    slides: 15,
    lang: "en-US",
    style: "default",
    color: { background: "rgba(234, 179, 8, 0.1)", color: "#EAB308" },
  },
  {
    id: "iot-engineering",
    icon: "📱",
    title: {
      en: "IoT Applications in Engineering",
      zh: "物联网在工程中的应用",
    },
    slides: 12,
    lang: "en-US",
    style: "traditional",
    color: { background: "rgba(20, 184, 166, 0.1)", color: "#14B8A6" },
  },
  {
    id: "green-engineering",
    icon: "♻️",
    title: {
      en: "Green Engineering Solutions",
      zh: "绿色工程解决方案",
    },
    slides: 10,
    lang: "en-US",
    style: "professional",
    color: { background: "rgba(132, 204, 22, 0.1)", color: "#84CC16" },
  },
  {
    id: "vr-engineering",
    icon: "🥽",
    title: {
      en: "VR and AR in Engineering Design",
      zh: "工程设计中的VR和AR技术",
    },
    slides: 12,
    lang: "en-US",
    style: "traditional",
    color: { background: "rgba(217, 70, 239, 0.1)", color: "#D946EF" },
  },
  {
    id: "machine-learning",
    icon: "🧠",
    title: {
      en: "Machine Learning for Engineering Optimization",
      zh: "机器学习在工程优化中的应用",
    },
    slides: 15,
    lang: "en-US",
    style: "default",
    color: { background: "rgba(244, 63, 94, 0.1)", color: "#F43F5E" },
  },
];

export default examplePrompts;
