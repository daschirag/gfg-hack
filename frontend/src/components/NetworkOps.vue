<template>
  <div class="max-w-7xl mx-auto space-y-6 relative z-10">
    <!-- Training Statistics Banner -->
    <TrainingStats :metrics="metrics" />

    <!-- Top Row: Visualizer + Controls -->
    <div class="grid grid-cols-12 gap-6">
      <!-- Visualizer Panel -->
      <NetworkVisualizer :isTraining="isTraining" :metrics="metrics" />

      <!-- Controls & Live Graph -->
      <div class="col-span-12 lg:col-span-5 flex flex-col gap-6">
        <!-- Action Card -->
        <div class="glass-panel p-6 rounded-2xl">
          <h3 class="text-sm uppercase text-slate-400 font-bold mb-4">Protocol Controls</h3>
          <div class="flex gap-4">
            <button v-if="!isTraining" @click="$emit('start')" class="flex-1 bg-green-600 hover:bg-green-500 text-white font-bold py-4 rounded-xl shadow-lg shadow-green-900/20 transition-all active:scale-95 flex items-center justify-center gap-2">
              <i class="fa-solid fa-rocket"></i> INITIALIZE NETWORK
            </button>
            <button v-else @click="$emit('stop')" class="flex-1 bg-red-600 hover:bg-red-500 text-white font-bold py-4 rounded-xl shadow-lg shadow-red-900/20 transition-all active:scale-95 flex items-center justify-center gap-2">
              <i class="fa-solid fa-power-off"></i> TERMINATE
            </button>
          </div>
        </div>

        <!-- Live Graph -->
        <div class="glass-panel p-6 rounded-2xl flex-1 flex flex-col">
          <div class="flex justify-between items-end mb-4">
            <div>
              <h3 class="text-sm uppercase text-slate-400 font-bold">Global Accuracy</h3>
              <div class="text-3xl font-mono font-bold text-white mt-1">
                {{ latestMetric.accuracy ? (latestMetric.accuracy * 100).toFixed(2) : "0.00" }}%
              </div>
            </div>
            <div class="text-right">
              <div class="text-sm text-slate-400">Current Round</div>
              <div class="text-xl font-bold text-blue-400">{{ metrics.length }} / 25</div>
            </div>
          </div>

          <div class="flex-1 w-full h-40">
            <MetricsChart :metrics="metrics" />
          </div>
        </div>
      </div>
    </div>

    <!-- Bottom Row: Privacy + Fairness -->
    <div class="grid grid-cols-12 gap-6">
      <!-- Privacy Budget Panel -->
      <PrivacyTracker :metrics="metrics" />

      <!-- Fairness Analysis Panel -->
      <FairnessAnalysis :metrics="metrics" />
    </div>
  </div>
</template>

<script setup>
import MetricsChart from './MetricsChart.vue'
import TrainingStats from './TrainingStats.vue'
import NetworkVisualizer from './NetworkVisualizer.vue'
import PrivacyTracker from './PrivacyTracker.vue'
import FairnessAnalysis from './FairnessAnalysis.vue'
import { computed } from 'vue'

const props = defineProps({
  metrics: {
    type: Array,
    default: () => []
  },
  isTraining: Boolean
})

defineEmits(['start', 'stop'])

const latestMetric = computed(() => {
  return props.metrics.length > 0 ? props.metrics[props.metrics.length - 1] : {}
})
</script>
