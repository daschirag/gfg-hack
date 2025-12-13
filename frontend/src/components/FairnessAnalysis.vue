<template>
  <div class="col-span-12 lg:col-span-6 glass-panel p-6 rounded-2xl">
    <div class="flex items-center gap-2 mb-4">
      <i class="fa-solid fa-scale-balanced text-green-400 text-xl"></i>
      <h3 class="text-sm uppercase text-slate-400 font-bold">Fairness & Bias Analysis</h3>
    </div>

    <div v-if="latestMetric.fairness_score !== undefined" class="space-y-4">
      <div class="grid grid-cols-3 gap-3">
        <!-- Hospital A Performance -->
        <div class="bg-slate-800/50 rounded-lg p-3">
          <div class="flex items-center gap-1 mb-1">
            <i class="fa-solid fa-hospital text-blue-400 text-xs"></i>
            <span class="text-xs text-slate-400">Hospital A</span>
          </div>
          <div class="text-xl font-bold text-blue-400">
            {{ (latestMetric.hospital_a_accuracy * 100).toFixed(1) }}%
          </div>
        </div>

        <!-- Hospital B Performance -->
        <div class="bg-slate-800/50 rounded-lg p-3">
          <div class="flex items-center gap-1 mb-1">
            <i class="fa-solid fa-hospital text-purple-400 text-xs"></i>
            <span class="text-xs text-slate-400">Hospital B</span>
          </div>
          <div class="text-xl font-bold text-purple-400">
            {{ (latestMetric.hospital_b_accuracy * 100).toFixed(1) }}%
          </div>
        </div>

        <!-- Fairness Score -->
        <div class="bg-slate-800/50 rounded-lg p-3">
          <div class="flex items-center gap-1 mb-1">
            <i class="fa-solid fa-balance-scale text-green-400 text-xs"></i>
            <span class="text-xs text-slate-400">Fairness</span>
          </div>
          <div class="text-xl font-bold"
            :class="{
              'text-green-400': latestMetric.fairness_score > 0.95,
              'text-yellow-400': latestMetric.fairness_score > 0.90 && latestMetric.fairness_score <= 0.95,
              'text-red-400': latestMetric.fairness_score <= 0.90
            }">
            {{ (latestMetric.fairness_score * 100).toFixed(1) }}%
          </div>
        </div>
      </div>

      <div class="bg-slate-800/30 rounded-lg p-3 border-l-4 border-green-500">
        <p class="text-xs text-slate-400">
          <i class="fa-solid fa-info-circle mr-1"></i>
          <strong>Fairness Score:</strong> Measures equal performance across hospitals.
          Gap: {{ (latestMetric.fairness_gap * 100).toFixed(2) }}%
          {{ latestMetric.fairness_score > 0.95 ? " ✅ No significant bias detected." : " ⚠️ Performance gap detected." }}
        </p>
      </div>
    </div>
    <div v-else class="text-center text-slate-500 py-8">
      <i class="fa-solid fa-chart-bar text-3xl mb-2"></i>
      <p class="text-sm">Fairness metrics will appear after training starts</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  metrics: {
    type: Array,
    default: () => []
  }
})

const latestMetric = computed(() => {
  return props.metrics.length > 0 ? props.metrics[props.metrics.length - 1] : {}
})
</script>
