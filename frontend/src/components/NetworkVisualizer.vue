<template>
  <div class="col-span-12 lg:col-span-7 glass-panel rounded-2xl p-6 h-[500px] relative flex flex-col">
    <div class="flex justify-between items-center mb-6">
      <h2 class="text-lg font-semibold flex items-center">
        <span class="w-3 h-3 rounded-full mr-2" :class="isTraining ? 'bg-green-500 animate-pulse' : 'bg-red-500'"></span>
        Real-Time Network Topology
      </h2>
      <div class="text-xs text-slate-400 font-mono">
        ENCRYPTION: AES-256 <span class="mx-2">|</span> PRIVACY: ε={{ latestMetric.privacy_epsilon ? latestMetric.privacy_epsilon.toFixed(1) : '4.2' }}
      </div>
    </div>

    <div class="flex-1 relative border border-slate-700/50 rounded-xl bg-slate-900/50 overflow-hidden">
      <!-- Server Node -->
      <div class="absolute top-[20%] left-1/2 transform -translate-x-1/2 -translate-y-1/2 flex flex-col items-center z-20">
        <div class="w-16 h-16 rounded-full bg-slate-800 border-2 border-blue-500 flex items-center justify-center text-2xl shadow-[0_0_20px_rgba(59,130,246,0.3)]" :class="{ 'pulse-ring': isTraining }">
          <i class="fa-solid fa-server text-blue-400"></i>
        </div>
        <span class="mt-2 text-sm font-bold text-blue-200 bg-slate-900/80 px-2 rounded">AGGREGATOR</span>
      </div>

      <!-- Hospital A -->
      <div class="absolute bottom-[20%] left-[20%] transform -translate-x-1/2 flex flex-col items-center z-20">
        <div class="w-14 h-14 rounded-full bg-slate-800 border-2 border-green-500 flex items-center justify-center text-xl shadow-[0_0_20px_rgba(34,197,94,0.3)]">
          <i class="fa-solid fa-hospital text-green-400"></i>
        </div>
        <span class="mt-2 text-xs text-slate-300">Client A (Boston)</span>
      </div>

      <!-- Hospital B -->
      <div class="absolute bottom-[20%] left-[80%] transform -translate-x-1/2 flex flex-col items-center z-20">
        <div class="w-14 h-14 rounded-full bg-slate-800 border-2 border-green-500 flex items-center justify-center text-xl shadow-[0_0_20px_rgba(34,197,94,0.3)]">
          <i class="fa-solid fa-hospital text-green-400"></i>
        </div>
        <span class="mt-2 text-xs text-slate-300">Client B (London)</span>
      </div>

      <svg class="absolute top-0 left-0 w-full h-full pointer-events-none stroke-slate-700" stroke-width="2">
        <line x1="50%" y1="20%" x2="20%" y2="60%" stroke-dasharray="5,5" />
        <line x1="50%" y1="20%" x2="80%" y2="60%" stroke-dasharray="5,5" />
      </svg>

      <div v-if="isTraining">
        <div class="packet packet-down-a"></div>
        <div class="packet packet-down-b"></div>
        <div class="packet packet-up-a"></div>
        <div class="packet packet-up-b"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  isTraining: Boolean,
  metrics: {
    type: Array,
    default: () => []
  }
})

const latestMetric = computed(() => {
  return props.metrics.length > 0 ? props.metrics[props.metrics.length - 1] : {}
})
</script>
