<template>
  <div class="col-span-12 lg:col-span-6 glass-panel p-6 rounded-2xl">
    <div class="flex items-center gap-2 mb-4">
      <i class="fa-solid fa-shield-halved text-purple-400 text-xl"></i>
      <h3 class="text-sm uppercase text-slate-400 font-bold">Differential Privacy Tracker</h3>
    </div>

    <div v-if="latestMetric.privacy_epsilon" class="space-y-4">
      <div class="bg-slate-800/50 rounded-lg p-4">
        <div class="flex justify-between items-center mb-2">
          <span class="text-slate-400 text-sm">Differential Privacy Metric (ε)</span>
          <span class="px-2 py-1 rounded text-xs font-bold"
            :class="{
              'bg-green-900/50 text-green-400': latestMetric.privacy_risk === 'LOW',
              'bg-yellow-900/50 text-yellow-400': latestMetric.privacy_risk === 'MEDIUM',
              'bg-red-900/50 text-red-400': latestMetric.privacy_risk === 'HIGH'
            }">
            {{ latestMetric.privacy_risk }} RISK
          </span>
        </div>
        <div class="text-3xl font-mono font-bold text-purple-400">
          ε = {{ latestMetric.privacy_epsilon.toFixed(2) }}
        </div>
        <div class="text-xs text-slate-500 mt-1">
          δ = {{ latestMetric.privacy_delta.toExponential(1) }}
        </div>
      </div>

      <div class="space-y-3">
        <div class="flex justify-between text-xs text-slate-400">
          <span>Differential Privacy Applied</span>
          <span>
            {{ Math.min(100, (latestMetric.privacy_epsilon / 10) * 100).toFixed(0) }}%
          </span>
        </div>

        <div class="h-3 bg-slate-700 rounded-full overflow-hidden">
          <div
            class="h-full transition-all duration-500"
            :class="{
              'bg-green-500': latestMetric.privacy_risk === 'LOW',
              'bg-yellow-500': latestMetric.privacy_risk === 'MEDIUM',
              'bg-red-500': latestMetric.privacy_risk === 'HIGH'
            }"
            :style="{ width: `${Math.min(100, (latestMetric.privacy_epsilon / 10) * 100)}%` }"
          ></div>
        </div>

        <p class="text-xs text-slate-400 leading-relaxed">
          🔒 <strong>Patient Privacy Status:</strong>
          The model uses <span class="text-purple-400 font-medium">differential privacy</span> to ensure that
          individual patient records <strong>cannot be identified or reconstructed</strong>.
          Lower ε values indicate stronger privacy protection.
        </p>
      </div>
    </div>
    <div v-else class="text-center text-slate-500 py-8">
      <i class="fa-solid fa-shield text-3xl mb-2"></i>
      <p class="text-sm">Start training to track privacy budget</p>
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
