const video = document.getElementById("video");
const capturedImg = document.getElementById("captured-img");

const captureBtn = document.getElementById("capture-btn");
const retakeBtn = document.getElementById("retake-btn");
const predictBtn = document.getElementById("predict-btn");

let stream;
let capturedBlob;

// RESULT ELEMENTS
const foodEl = document.getElementById("food");
const confidenceEl = document.getElementById("confidence");
const calEl = document.getElementById("calories");
const proteinEl = document.getElementById("protein");
const carbsEl = document.getElementById("carbs");
const fatEl = document.getElementById("fat");
const fiberEl = document.getElementById("fiber");
const sugarEl = document.getElementById("sugar");

// ----------------------------
// START CAMERA
// ----------------------------
navigator.mediaDevices.getUserMedia({ video: true })
  .then(s => {
    stream = s;
    video.srcObject = stream;
  })
  .catch(err => console.error("Camera error:", err));


// ----------------------------
// CAPTURE FRAME
// ----------------------------
captureBtn.addEventListener("click", () => {
  const canvas = document.createElement("canvas");
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;

  const ctx = canvas.getContext("2d");
  ctx.drawImage(video, 0, 0);

  canvas.toBlob(blob => {
    capturedBlob = blob;

    capturedImg.src = URL.createObjectURL(blob);
    capturedImg.classList.remove("hidden");

    video.classList.add("hidden");

    captureBtn.classList.add("hidden");
    retakeBtn.classList.remove("hidden");
    predictBtn.classList.remove("hidden");

  }, "image/jpeg");
});


// ----------------------------
// RETAKE PHOTO
// ----------------------------
retakeBtn.addEventListener("click", () => {
  capturedImg.classList.add("hidden");
  video.classList.remove("hidden");

  captureBtn.classList.remove("hidden");
  retakeBtn.classList.add("hidden");
  predictBtn.classList.add("hidden");
});


// ----------------------------
// PREDICT PHOTO
// ----------------------------
predictBtn.addEventListener("click", async () => {
  if (!capturedBlob) {
    alert("No image captured.");
    return;
  }

  const formData = new FormData();
  formData.append("image", capturedBlob, "capture.jpg");

  try {
    // ✅ IMPORTANT: Use relative URL so it works on Render/HF/etc
    const res = await fetch("/predict", {
      method: "POST",
      body: formData,
    });

    // If backend throws 500, still parse message
    const data = await res.json().catch(() => ({}));

    if (!res.ok || data.error) {
      console.error("Predict error:", data);
      alert(`Prediction failed: ${data.error || "Server error"}`);
      return;
    }

    const formatted = (data.food || "").replace(/_/g, " ").toUpperCase();

    foodEl.textContent = `Food: ${formatted}`;
    confidenceEl.textContent = `Confidence: ${(data.confidence * 100).toFixed(1)}%`;
    calEl.textContent = `Calories: ${data.calories}`;
    proteinEl.textContent = `Protein: ${data.protein} g`;
    carbsEl.textContent = `Carbs: ${data.carbs} g`;
    fatEl.textContent = `Fat: ${data.fat} g`;
    fiberEl.textContent = `Fiber: ${data.fiber} g`;
    sugarEl.textContent = `Sugar: ${data.sugar} g`;

  } catch (err) {
    console.error(err);
    alert("Prediction failed: Network error");
  }
});
