<template>
  <div v-if="metrics.length > 0" class="glass-panel rounded-2xl p-4 animation-fade-in">
    <div class="grid grid-cols-5 gap-4">
      <!-- Progress -->
      <div class="flex items-center gap-3">
        <div class="w-12 h-12 rounded-full bg-blue-900/50 flex items-center justify-center">
          <i class="fa-solid fa-chart-line text-blue-400 text-xl"></i>
        </div>
        <div>
          <div class="text-xs text-slate-400">Progress</div>
          <div class="text-lg font-bold text-white">
            {{ latestMetric.progress_percentage?.toFixed(0) || 0 }}%
          </div>
        </div>
      </div>

      <!-- Elapsed Time -->
      <div class="flex items-center gap-3">
        <div class="w-12 h-12 rounded-full bg-purple-900/50 flex items-center justify-center">
          <i class="fa-solid fa-clock text-purple-400 text-xl"></i>
        </div>
        <div>
          <div class="text-xs text-slate-400">Elapsed</div>
          <div class="text-lg font-bold text-white">
            {{ latestMetric.elapsed_minutes?.toFixed(1) || 0 }}m
          </div>
        </div>
      </div>

      <!-- ETA -->
      <div class="flex items-center gap-3">
        <div class="w-12 h-12 rounded-full bg-green-900/50 flex items-center justify-center">
          <i class="fa-solid fa-hourglass-half text-green-400 text-xl"></i>
        </div>
        <div>
          <div class="text-xs text-slate-400">ETA</div>
          <div class="text-lg font-bold text-white">
            {{ latestMetric.eta_minutes?.toFixed(1) || 0 }}m
          </div>
        </div>
      </div>

      <!-- Training Speed -->
      <div class="flex items-center gap-3">
        <div class="w-12 h-12 rounded-full bg-orange-900/50 flex items-center justify-center">
          <i class="fa-solid fa-gauge-high text-orange-400 text-xl"></i>
        </div>
        <div>
          <div class="text-xs text-slate-400">Speed</div>
          <div class="text-lg font-bold text-white">
            {{ latestMetric.training_speed?.toFixed(2) || 0 }}
          </div>
          <div class="text-xs text-slate-500">rounds/min</div>
        </div>
      </div>

      <!-- Current Round -->
      <div class="flex items-center gap-3">
        <div class="w-12 h-12 rounded-full bg-cyan-900/50 flex items-center justify-center">
          <i class="fa-solid fa-rotate text-cyan-400 text-xl"></i>
        </div>
        <div>
          <div class="text-xs text-slate-400">Round</div>
          <div class="text-lg font-bold text-white">
            {{ metrics.length }} / 25
          </div>
        </div>
      </div>
    </div>

    <!-- Progress Bar -->
    <div class="mt-4">
      <div class="h-2 bg-slate-700 rounded-full overflow-hidden">
        <div
          class="h-full bg-gradient-to-r from-blue-500 to-purple-500 transition-all duration-500"
          :style="{ width: `${latestMetric.progress_percentage || 0}%` }"
        ></div>
      </div>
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
