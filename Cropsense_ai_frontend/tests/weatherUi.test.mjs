import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { en } from "../src/i18n/en.ts";
import { hi } from "../src/i18n/hi.ts";
import { kn } from "../src/i18n/kn.ts";
import { mr } from "../src/i18n/mr.ts";
import {
  translateWeatherCondition,
  translateWindDirection,
} from "../src/lib/weatherTranslation.ts";

test("all weather dictionaries expose the same localized keys", () => {
  const englishKeys = Object.keys(en).sort();
  for (const dictionary of [hi, kn, mr]) {
    assert.deepEqual(Object.keys(dictionary).sort(), englishKeys);
  }
});

test("common and severe WMO conditions use localized categories", () => {
  assert.equal(translateWeatherCondition("Clear Sky", en), en.weatherClearSky);
  assert.equal(translateWeatherCondition("Depositing rime fog", en), en.weatherFoggy);
  assert.equal(translateWeatherCondition("Light freezing drizzle", en), en.weatherDrizzle);
  assert.equal(translateWeatherCondition("Moderate drizzle", en), en.weatherDrizzle);
  assert.equal(translateWeatherCondition("Slight rain showers", en), en.rainy);
  assert.equal(translateWeatherCondition("Heavy freezing rain", en), en.rainy);
  assert.equal(translateWeatherCondition("Moderate snowfall", en), en.weatherSnow);
  assert.equal(translateWeatherCondition("Snow grains", en), en.weatherSnow);
  assert.equal(translateWeatherCondition("Heavy snow showers", en), en.weatherSnow);
  assert.equal(translateWeatherCondition("Thunderstorm with hail", en), en.weatherThunderstorm);
  assert.equal(translateWeatherCondition("Thunderstorm with heavy hail", en), en.weatherThunderstorm);
  assert.equal(translateWeatherCondition("Unavailable", en), en.weatherUnavailable);
  assert.equal(translateWindDirection("nw", en), en.windNW);
});

test("weather UI renders the full forecast with accessible units and mobile controls", () => {
  const page = readFileSync(new URL("../src/pages/Weather.tsx", import.meta.url), "utf8");
  const api = readFileSync(new URL("../src/lib/api/weatherApi.ts", import.meta.url), "utf8");

  assert.match(page, /sevenDayForecast/);
  assert.doesNotMatch(page, /fiveDayForecast/);
  assert.match(page, /forecast\.hourly\.slice\(0, 24\)/);
  assert.match(page, /flex-col gap-2 sm:flex-row/);
  assert.match(page, /htmlFor="weather-location-search"/);
  assert.match(page, /role="status"/);
  assert.match(page, /aria-busy=\{loading\}/);
  assert.match(page, /<table className="sr-only">/);
  assert.match(page, /°C/);
  assert.match(page, /mm/);
  assert.match(page, /formatObservationTime/);
  assert.match(page, /Promise\.allSettled/);
  assert.match(page, /formatMetric/);
  assert.doesNotMatch(page, /(?:current|day|hour)\.emoji/);
  assert.doesNotMatch(page, /°N, .*°E/);
  assert.match(api, /feels_like: number \| null/);
  assert.match(api, /humidity: number \| null/);
  assert.match(api, /\/api\/live-weather\/current/);
  assert.match(api, /\/api\/live-weather\/forecast/);
  assert.match(api, /\/api\/live-weather\/geocode/);
});
