// ============================================================
// CropSense AI — Mock Data
// Structured for easy replacement with real API responses.
// ============================================================

// ---------- Weather ----------
export interface WeatherCurrent {
  temperature: number;
  condition: string;
  humidity: number;
  rainfall: number;
  wind: number;
  location: string;
}

export interface WeatherDay {
  day: string;
  icon: string;
  tempHigh: number;
  condition: string;
  rainfall: number;
}

export const mockCurrentWeather: WeatherCurrent = {
  temperature: 28,
  condition: "Partly Cloudy",
  humidity: 68,
  rainfall: 2,
  wind: 12,
  location: "Belagavi",
};

export const mockForecast: WeatherDay[] = [
  { day: "Monday", icon: "☀️", tempHigh: 28, condition: "Sunny", rainfall: 0 },
  {
    day: "Tuesday",
    icon: "🌧️",
    tempHigh: 25,
    condition: "Rainy",
    rainfall: 14,
  },
  {
    day: "Wednesday",
    icon: "🌧️",
    tempHigh: 26,
    condition: "Rainy",
    rainfall: 8,
  },
  {
    day: "Thursday",
    icon: "☀️",
    tempHigh: 29,
    condition: "Sunny",
    rainfall: 0,
  },
  {
    day: "Friday",
    icon: "☀️",
    tempHigh: 30,
    condition: "Sunny",
    rainfall: 0,
  },
];

export const mockWeatherChart = [
  { day: "Mon", temp: 28, rainfall: 0 },
  { day: "Tue", temp: 25, rainfall: 14 },
  { day: "Wed", temp: 26, rainfall: 8 },
  { day: "Thu", temp: 29, rainfall: 0 },
  { day: "Fri", temp: 30, rainfall: 0 },
];

// ---------- Disease Detection ----------
export interface DiseaseResult {
  disease: string;
  confidence: number;
  severity: string;
  treatment: string;
  prevention: string[];
}

export const mockDiseaseResult: DiseaseResult = {
  disease: "Late Blight",
  confidence: 96.4,
  severity: "Moderate",
  treatment:
    "Follow appropriate crop protection guidance and consult local agricultural experts before applying chemicals. Apply copper-based fungicides early and remove infected leaves.",
  prevention: [
    "Use disease-resistant crop varieties",
    "Ensure proper spacing between plants for air circulation",
    "Avoid overhead irrigation to reduce leaf wetness",
    "Remove and destroy infected plant debris",
    "Rotate crops every season to break disease cycles",
  ],
};

// ---------- Crop Recommendation ----------
export interface CropResult {
  name: string;
  emoji: string;
  suitability: number;
  reasons: string[];
}

export const mockCropRecommendation: CropResult = {
  name: "Maize",
  emoji: "🌽",
  suitability: 92,
  reasons: [
    "Suitable soil conditions",
    "Suitable temperature",
    "Suitable rainfall",
  ],
};

export const mockAlternativeCrops: CropResult[] = [
  {
    name: "Rice",
    emoji: "🌾",
    suitability: 85,
    reasons: ["Good moisture levels", "Suitable pH"],
  },
  {
    name: "Soybean",
    emoji: "🫘",
    suitability: 78,
    reasons: ["Nitrogen-fixing crop", "Suitable climate"],
  },
  {
    name: "Wheat",
    emoji: "🌾",
    suitability: 72,
    reasons: ["Cool season crop", "Moderate water needs"],
  },
];

// ---------- Yield Prediction ----------
export interface YieldResult {
  estimatedYield: number;
  unit: string;
  rangeLow: number;
  rangeHigh: number;
  productivity: number;
  productivityUnit: string;
}

export const mockYieldResult: YieldResult = {
  estimatedYield: 2850,
  unit: "kg",
  rangeLow: 2600,
  rangeHigh: 3100,
  productivity: 1140,
  productivityUnit: "kg/acre",
};

export const mockYieldChart = [
  { label: "Low", value: 2600 },
  { label: "Predicted", value: 2850 },
  { label: "High", value: 3100 },
];

// ---------- Irrigation ----------
export interface IrrigationResult {
  shouldIrrigate: boolean;
  recommendation: string;
  reason: string;
  nextTime: string;
}

export const mockIrrigationResult: IrrigationResult = {
  shouldIrrigate: false,
  recommendation: "DO NOT IRRIGATE TODAY",
  reason: "Rain is expected within the next 12 hours.",
  nextTime: "Tomorrow, 6:00 AM – 7:00 AM",
};
