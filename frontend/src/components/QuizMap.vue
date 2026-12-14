<script setup>
defineProps({ mapData: Object, regionStatus: Object, zoom: Number, chips: Array, clickable: Boolean, wrongRegion: String })
defineEmits(['pick'])
</script>

<template>
  <div class="map-scroll">
    <svg :class="['map', { clickable }]" :style="{ width: zoom * 100 + '%' }" :viewBox="`0 0 ${mapData.width} ${mapData.height}`">
      <path class="context" :d="mapData.context" />
      <g v-for="r in mapData.regions" :key="r.id"
         :class="['region', regionStatus[r.id], { wrong: wrongRegion === r.id }]"
         @click="clickable && $emit('pick', r.id)">
        <path :d="r.d" />
      </g>
      <!-- markers in a separate layer so no country shape can cover them -->
      <g v-for="r in mapData.regions.filter(r => r.marker)" :key="'m' + r.id"
         :class="['region', regionStatus[r.id], { wrong: wrongRegion === r.id }]"
         @click="clickable && $emit('pick', r.id)">
        <circle :cx="r.marker[0]" :cy="r.marker[1]" :r="mapData.markerRadius ?? 5" />
      </g>
      <g v-if="mapData.inset" class="inset">
        <clipPath id="inset-clip"><rect :x="mapData.inset.x" :y="mapData.inset.y" :width="mapData.inset.width" :height="mapData.inset.height" /></clipPath>
        <rect class="inset-bg" :x="mapData.inset.x" :y="mapData.inset.y" :width="mapData.inset.width" :height="mapData.inset.height" />
        <g clip-path="url(#inset-clip)">
          <path class="context" :d="mapData.inset.context" />
          <g v-for="r in mapData.inset.regions" :key="'i' + r.id"
             :class="['region', regionStatus[r.id], { wrong: wrongRegion === r.id }]"
             @click="clickable && $emit('pick', r.id)">
            <path :d="r.d" />
          </g>
          <g v-for="r in mapData.inset.regions.filter(r => r.marker)" :key="'im' + r.id"
             :class="['region', regionStatus[r.id], { wrong: wrongRegion === r.id }]"
             @click="clickable && $emit('pick', r.id)">
            <circle :cx="r.marker[0]" :cy="r.marker[1]" r="3.5" />
          </g>
        </g>
        <rect class="inset-frame" :x="mapData.inset.x" :y="mapData.inset.y" :width="mapData.inset.width" :height="mapData.inset.height" />
      </g>
    </svg>
  </div>
  <div class="chips">
    <span v-for="s in chips" :key="s.index" :class="['chip', s.status]">{{ s.answer }}</span>
  </div>
</template>
