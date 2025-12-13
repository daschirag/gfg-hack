<template>
  <div class="max-w-6xl mx-auto glass-panel rounded-2xl p-8 relative z-10">
    <h2 class="text-2xl font-bold mb-6 flex items-center gap-3">
      <i class="fa-solid fa-microscope text-blue-400"></i> AI Diagnostics Lab
    </h2>

    <div class="grid grid-cols-2 gap-8">
      <!-- Upload Section -->
      <div class="border-2 border-dashed border-slate-600 rounded-xl p-8 text-center hover:border-blue-500 transition-colors bg-slate-800/50">
        <input
          type="file"
          id="fileInput"
          class="hidden"
          accept="image/*"
          @change="handleFileSelect"
        />
        <label for="fileInput" class="cursor-pointer flex flex-col items-center gap-4">
          <img v-if="preview" :src="preview" alt="Preview" class="max-h-64 rounded-lg shadow-lg" />
          <div v-else>
             <div class="w-16 h-16 bg-slate-700 rounded-full flex items-center justify-center text-2xl mx-auto mb-4">
                <i class="fa-solid fa-cloud-arrow-up text-slate-400"></i>
             </div>
             <div>
                <p class="font-medium text-slate-300">Click to upload X-Ray</p>
                <p class="text-sm text-slate-500 mt-1">Supports PNG, JPG (DICOM sim)</p>
             </div>
          </div>
        </label>
      </div>

      <!-- Results Section -->
      <div class="flex flex-col justify-center">
         <div v-if="!preview" class="text-center text-slate-500">
            <i class="fa-solid fa-arrow-left mr-2"></i> Upload scan to begin analysis
         </div>
         <div v-else class="space-y-6">
            <div v-if="!prediction">
               <button
                  @click="runDiagnosis"
                  :disabled="loadingPred"
                  class="w-full bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 text-white font-bold py-3 rounded-lg transition-all"
               >
                  <i v-if="loadingPred" class="fa-solid fa-circle-notch fa-spin"></i>
                  <span v-else>RUN ANALYSIS</span>
               </button>
               <button
                  @click="resetUpload"
                  class="w-full bg-slate-700 hover:bg-slate-600 text-white font-bold py-3 rounded-lg transition-all"
               >
                  CANCEL
               </button>
            </div>
            <div v-else>
               <!-- Prediction Result -->
               <div class="bg-slate-800 rounded-xl p-6 border border-slate-700 animation-fade-in">
                  <div class="flex justify-between items-start mb-4">
                     <div>
                        <p class="text-sm text-slate-400 uppercase font-bold">Prediction</p>
                        <h3 class="text-3xl font-bold" :class="prediction.prediction === 'PNEUMONIA' ? 'text-red-400' : 'text-green-400'">
                           {{ prediction.prediction }}
                        </h3>
                     </div>
                     <div class="text-right">
                        <p class="text-sm text-slate-400 uppercase font-bold">Confidence</p>
                        <p class="text-2xl font-mono">{{ prediction.confidence.toFixed(1) }}%</p>
                     </div>
                  </div>

                  <div class="space-y-3">
                     <div class="flex justify-between text-xs text-slate-400">
                        <span>Normal</span>
                        <span>Pneumonia</span>
                     </div>
                     <div class="h-4 bg-slate-700 rounded-full overflow-hidden flex relative">
                        <div class="h-full bg-green-500 transition-all duration-1000" :style="{ width: `${prediction.probabilities?.normal * 100 || 0}%` }"></div>
                        <div class="h-full bg-red-500 transition-all duration-1000" :style="{ width: `${prediction.probabilities?.pneumonia * 100 || 0}%` }"></div>
                     </div>
                  </div>
               </div>

               <button v-if="heatmapUrl"
                  @click="showExplanation = !showExplanation"
                  class="w-full bg-purple-600 hover:bg-purple-500 text-white font-bold py-3 rounded-lg transition-all flex items-center justify-center gap-2"
               >
                  <i class="fa-solid fa-brain"></i>
                  {{ showExplanation ? 'HIDE' : 'SHOW' }} AI EXPLANATION
               </button>

               <button
                  @click="resetUpload"
                  class="w-full bg-green-600 hover:bg-green-500 text-white font-bold py-3 rounded-lg transition-all flex items-center justify-center gap-2"
               >
                  <i class="fa-solid fa-cloud-arrow-up"></i> UPLOAD ANOTHER IMAGE
               </button>
            </div>
         </div>
      </div>
    </div>

    <div v-if="showExplanation && heatmapUrl" class="mt-8 glass-panel rounded-xl p-6 animation-fade-in">
       <div class="flex items-center gap-3 mb-4">
          <i class="fa-solid fa-fire text-orange-400 text-xl"></i>
          <h3 class="text-lg font-bold">Explainable AI (Grad-CAM Heatmap)</h3>
       </div>
       <p class="text-sm text-slate-400 mb-4">
          Red/yellow areas show where the AI model focused to make its decision.
          Hotter colors indicate higher importance.
       </p>
       <div class="flex justify-center">
          <img :src="heatmapUrl" alt="Grad-CAM Heatmap" class="max-w-md rounded-lg shadow-2xl border-2 border-orange-500/30" />
       </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const API_URL = `http://${window.location.hostname}:8081`

const selectedFile = ref(null)
const preview = ref(null)
const prediction = ref(null)
const loadingPred = ref(false)
const showExplanation = ref(false)
const heatmapUrl = ref(null)

const handleFileSelect = (e) => {
  const file = e.target.files[0]
  if (file) {
    selectedFile.value = file
    preview.value = URL.createObjectURL(file)
    prediction.value = null
    heatmapUrl.value = null
    showExplanation.value = false
  }
}

const resetUpload = () => {
  selectedFile.value = null
  preview.value = null
  prediction.value = null
  loadingPred.value = false
  heatmapUrl.value = null
  showExplanation.value = false
  const input = document.getElementById('fileInput')
  if (input) input.value = ''
}

const runDiagnosis = async () => {
  if (!selectedFile.value) return
  loadingPred.value = true

  const formData = new FormData()
  formData.append('file', selectedFile.value)

  try {
    const res = await fetch(`${API_URL}/predict/explain`, {
      method: 'POST',
      body: formData
    })
    const data = await res.json()

    // Normalize probabilities if needed (API returns 0-1, we need %)
    // Wait, API returns 0-1. In the template I multiplied by 100.
    // But wait, the API response in index.html was:
    // normal_prob = probabilities[0][0].item()
    // In index.html: prediction.probabilities.normal (which was likely 0-100 or 0-1?)
    // Let's check api.py.
    // api.py returns:
    // "probabilities": {"normal": normal_prob, "pneumonia": pneumonia_prob}
    // where normal_prob is 0.0-1.0.
    // In index.html: style={{ width: `${prediction.probabilities.normal}%` }}
    // Wait, if it's 0.8, then width is 0.8%. That's wrong.
    // In index.html it was: style={{ width: `${prediction.probabilities.normal}%` }}
    // Maybe the API was returning percentage?
    // api.py: normal_prob = probabilities[0][0].item() (0-1)
    // So index.html was actually showing tiny bars? Or maybe I misread.
    // Ah, in index.html I wrote:
    // style={{ width: `${prediction.probabilities.normal}%` }}
    // If normal_prob is 0.9, width is 0.9%. That's invisible.
    // It should be * 100.
    // I fixed it in the Vue template above: `${prediction.probabilities?.normal * 100 || 0}%`

    prediction.value = data

    if (data.heatmap_url) {
      heatmapUrl.value = `${API_URL}${data.heatmap_url}?t=${Date.now()}`
    }
  } catch (e) {
    console.error('Error:', e)
    alert("Error running diagnosis. Is the server running?")
  }
  loadingPred.value = false
}
</script>
