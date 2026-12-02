<script setup>
defineProps({ mapData: Object, regionStatus: Object, zoom: Number, chips: Array })
</script>

<template>
  <div class="map-scroll">
    <svg class="map" :style="{ width: zoom * 100 + '%' }" :viewBox="`0 0 ${mapData.width} ${mapData.height}`">
      <path class="context" :d="mapData.context" />
      <g v-for="r in mapData.regions" :key="r.id" :class="['region', regionStatus[r.id]]">
        <path :d="r.d" />
        <circle v-if="r.marker" :cx="r.marker[0]" :cy="r.marker[1]" :r="mapData.markerRadius ?? 5" />
      </g>
    </svg>
  </div>
  <div class="chips">
    <span v-for="s in chips" :key="s.index" :class="['chip', s.status]">{{ s.answer }}</span>
  </div>
</template>
