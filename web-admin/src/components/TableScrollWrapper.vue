<template>
  <div class="tsw-container">
    <div ref="topBar" class="tsw-top-scrollbar" @scroll="onTopScroll">
      <div :style="{ width: scrollWidth + 'px', height: '1px' }"></div>
    </div>
    <div ref="slotWrap">
      <slot />
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'

export default {
  name: 'TableScrollWrapper',
  setup() {
    const topBar = ref(null)
    const slotWrap = ref(null)
    const scrollWidth = ref(0)
    let scrollEl = null
    let headerEl = null
    let resizeObserver = null
    let mutationObserver = null
    let scrollHandler = null

    const findEls = () => {
      if (!slotWrap.value) return false
      const prev = scrollEl
      scrollEl = slotWrap.value.querySelector('.el-table__body-wrapper')
      headerEl = slotWrap.value.querySelector('.el-table__header-wrapper')
      return !!scrollEl
    }

    const updateWidth = () => {
      if (scrollEl) scrollWidth.value = scrollEl.scrollWidth
    }

    const bindScroll = () => {
      if (!scrollEl) return
      updateWidth()

      if (resizeObserver) resizeObserver.disconnect()
      resizeObserver = new ResizeObserver(() => updateWidth())
      resizeObserver.observe(scrollEl)

      if (scrollHandler) scrollEl.removeEventListener('scroll', scrollHandler)
      scrollHandler = () => {
        if (topBar.value) topBar.value.scrollLeft = scrollEl.scrollLeft
      }
      scrollEl.addEventListener('scroll', scrollHandler, { passive: true })
    }

    const onTopScroll = (e) => {
      if (!scrollEl) findEls()
      if (!headerEl) headerEl = slotWrap.value?.querySelector('.el-table__header-wrapper')
      const left = e.target.scrollLeft
      if (scrollEl) scrollEl.scrollLeft = left
      if (headerEl) headerEl.scrollLeft = left
    }

    const setup = () => {
      if (findEls()) bindScroll()
      if (slotWrap.value && !mutationObserver) {
        mutationObserver = new MutationObserver(() => {
          if (!scrollEl) {
            if (findEls()) bindScroll()
          } else if (!document.contains(scrollEl)) {
            // scrollEl was removed from DOM, re-find
            if (findEls()) bindScroll()
          }
          updateWidth()
        })
        mutationObserver.observe(slotWrap.value, { childList: true, subtree: true })
      }
    }

    onMounted(() => {
      nextTick(setup)
      // Retry several times for slow-rendering tables
      ;[300, 800, 1500].forEach(ms => {
        setTimeout(() => {
          if (!scrollEl || scrollWidth.value === 0) setup()
        }, ms)
      })
    })

    onUnmounted(() => {
      if (resizeObserver) resizeObserver.disconnect()
      if (mutationObserver) mutationObserver.disconnect()
      if (scrollEl && scrollHandler) scrollEl.removeEventListener('scroll', scrollHandler)
    })

    return { topBar, scrollWidth, onTopScroll }
  },
}
</script>

<style scoped>
.tsw-top-scrollbar {
  overflow-x: auto;
  overflow-y: hidden;
  height: 8px;
  margin-bottom: 2px;
}
.tsw-top-scrollbar::-webkit-scrollbar {
  height: 6px;
}
.tsw-top-scrollbar > div {
  height: 1px;
  pointer-events: none;
}
</style>
