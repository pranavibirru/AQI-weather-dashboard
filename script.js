function getAQICategory(aqi) {
  if (aqi <= 50) return { label: "Good", color: "green" };
  if (aqi <= 100) return { label: "Satisfactory", color: "yellow" };
  if (aqi <= 200) return { label: "Moderate", color: "orange" };
  if (aqi <= 300) return { label: "Poor", color: "red" };
  if (aqi <= 400) return { label: "Very Poor", color: "purple" };
  return { label: "Severe", color: "maroon" };
}

function getUVAdvice(uv) {
  if (uv === undefined || uv === null) return "UV data unavailable.";
  if (uv < 3) return "🧴 Low UV: Minimal protection required.use sunscreen before 4 pm.";
  if (uv < 6) return "🧴 Moderate UV: Use sunscreen if outdoors.";
  if (uv < 8) return "⚠️ High UV: Wear SPF 30+ and sunglasses.";
  if (uv < 11) return "🚨 Very High UV: Avoid midday sun, wear hat & sunscreen.";
  return "☠️ Extreme UV: Stay indoors during peak hours.";
}

function getAQIAdvice(aqi) {
  if (aqi === undefined || aqi === null || aqi === "N/A") return "AQI data unavailable.";
  if (aqi <= 50) return "✅ Air is clean. No mask needed.";
  if (aqi <= 100) return "🙂 Air is okay. Sensitive individuals may wear a mask.";
  if (aqi <= 200) return "😷 Moderate pollution: Consider a mask if outside long.";
  if (aqi <= 300) return "⚠️ Poor air quality: Wear a good mask (N95 or better).";
  if (aqi <= 400) return "🚨 Very poor: Avoid outdoor activities.";
  return "☠️ Severe pollution: Stay indoors with air filtration.";
}

const infoBox = document.getElementById("info-card");

async function fetchInfo(lat, lon) {
  infoBox.innerHTML = "Loading...";

  try {
    const res = await fetch(`http://127.0.0.1:8000/info?lat=${lat}&lon=${lon}`);
    const data = await res.json();

    const weather = data.weather?.current || {};
    const aqiData = data.aqi || {};
    const aod = data.aod?.aod_value ?? "N/A";

    const aqi = aqiData?.aqi ?? "N/A";
    const pm25 = aqiData?.pm25 ?? "N/A";
    const pm10 = aqiData?.pm10 ?? "N/A";
    const aqiStatus = aqiData?.status ?? "Unknown";
    const category = aqi !== "N/A" ? getAQICategory(aqi) : { label: "Unknown", color: "gray" };

    const loc = data.weather?.location;
    const locationLabel = loc ? `${loc.name}, ${loc.region}, ${loc.country}` : "Unknown Location";

    infoBox.innerHTML = `
      <h3>📍 ${locationLabel}</h3>
      <p><strong>Condition:</strong> ${weather.condition?.text || "N/A"}</p>
      <p><strong>Temperature:</strong> ${weather.temp_c ?? "--"}°C</p>
      <p><strong>Feels Like:</strong> ${weather.feelslike_c ?? "--"}°C</p>
      <p><strong>Humidity:</strong> ${weather.humidity ?? "--"}%</p>
      <p><strong>Cloud Cover:</strong> ${weather.cloud ?? "--"}%</p>
      <p><strong>Wind:</strong> ${weather.wind_kph ?? "--"} kph (${weather.wind_dir || "--"})</p>
      <p><strong>Gust:</strong> ${weather.gust_kph ?? "--"} kph</p>
      <p><strong>Pressure:</strong> ${weather.pressure_mb ?? "--"} mb (${weather.pressure_in ?? "--"} in)</p>
      <p><strong>Precipitation:</strong> ${weather.precip_mm ?? "--"} mm (${weather.precip_in ?? "--"} in)</p>
      <p><strong>Visibility:</strong> ${weather.vis_km ?? "--"} km (${weather.vis_miles ?? "--"} mi)</p>
      <p><strong>UV Index:</strong> ${weather.uv ?? "--"}</p>
      <p><strong>Wind Chill:</strong> ${weather.windchill_c ?? "--"}°C</p>
      <p><strong>Heat Index:</strong> ${weather.heatindex_c ?? "--"}°C</p>
      <p><strong>Dew Point:</strong> ${weather.dewpoint_c ?? "--"}°C</p>

      <p><strong>AQI:</strong> ${aqi}
        <span class="aqi-tag" style="background:${category.color}; color:white;">
          ${category.label}
        </span>
      </p>
      <p><strong>Status:</strong> ${aqiStatus}</p>
      <p><strong>PM2.5:</strong> ${pm25}</p>
      <p><strong>PM10:</strong> ${pm10}</p>
      <p><strong>AOD:</strong> ${aod}</p>
    `;

    // Update bottom safety box
    const uv = weather.uv;
    const uvComment = getUVAdvice(uv);
    const aqiComment = getAQIAdvice(aqi);
    document.getElementById("safety-box").innerHTML = `
      <h3>🛡️ Health & Safety Tips</h3>
      <p><strong>UV Index (${uv ?? "--"}):</strong> ${uvComment}</p>
      <p><strong>AQI (${aqi}):</strong> ${aqiComment}</p>
    `;
  } catch (err) {
    infoBox.innerHTML = `<span style="color:red;">❌ Error fetching data</span>`;
    console.error(err);
  }
}

// Setup map
let map = L.map("map").setView([22.5937, 78.9629], 5);
let marker = L.marker([22.5937, 78.9629]).addTo(map);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors"
}).addTo(map);

const geocoder = L.Control.geocoder({
  defaultMarkGeocode: false,
  expanded: true,
  placeholder: "Search location..."
})
.on("markgeocode", function (e) {
  const center = e.geocode.center;
  map.setView(center, 10);
  marker.setLatLng(center);
  fetchInfo(center.lat, center.lng);
})
.addTo(map);

window.onload = () => {
  const searchControl = document.querySelector(".leaflet-control-geocoder");
  const container = document.getElementById("search-bar");
  if (searchControl && container) container.appendChild(searchControl);

  if ("geolocation" in navigator) {
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const { latitude, longitude } = pos.coords;
        map.setView([latitude, longitude], 10);
        marker.setLatLng([latitude, longitude]);
        fetchInfo(latitude, longitude);
      },
      () => console.warn("Geolocation denied.")
    );
  }
};

function goToUserLocation() {
  if ("geolocation" in navigator) {
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const { latitude, longitude } = pos.coords;
        map.setView([latitude, longitude], 10);
        marker.setLatLng([latitude, longitude]);
        fetchInfo(latitude, longitude);
      },
      () => alert("Could not get your location.")
    );
  } else {
    alert("Geolocation not supported.");
  }
}

map.on("click", function (e) {
  const { lat, lng } = e.latlng;
  map.setView([lat, lng], 10);
  marker.setLatLng([lat, lng]);
  fetchInfo(lat, lng);
});
