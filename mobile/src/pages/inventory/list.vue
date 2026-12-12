<template>
  <view class="pg">
    <view class="sb">
      <input class="si" v-model="kw" placeholder="搜索物料名称 / 编码" confirm-type="search" @confirm="reload" />
      <text class="clr" v-if="kw" @click="clearKw">清空</text>
    </view>

    <view class="cd" v-for="i in list" :key="i.id">
      <view class="r">
        <text class="cn">{{ i.material_name || i.name || '未命名物料' }}</text>
        <text class="cq" :class="qtyClass(i)">{{ fmt(i.quantity) }}<text class="cu">{{ i.unit || '' }}</text></text>
      </view>
      <view class="r">
        <text class="cc">{{ i.material_code || i.code || '—' }}</text>
        <text class="safe" v-if="Number(i.safety_stock) > 0">安全库存 {{ fmt(i.safety_stock) }}</text>
      </view>
      <view class="r">
        <text class="cw">{{ i.warehouse_name || '未分配仓库' }}<text class="dot">·</text>{{ i.location_code || '未分配库位' }}</text>
        <text class="cs" v-if="i.specification">{{ i.specification }}</text>
      </view>
    </view>

    <view v-if="!list.length && !loading" class="em">暂无库存数据</view>
    <view v-if="list.length" class="more">{{ loading ? '加载中…' : (hasMore ? '上拉加载更多' : '没有更多了') }}</view>
  </view>
</template>
<script>
import { inventoryAPI } from '@/api/services'
export default {
  data() {
    return { kw: '', list: [], loading: false, hasMore: true, page: 1, pageSize: 20 }
  },
  onShow() { this.reload() },
  onReachBottom() { this.loadMore() },
  methods: {
    fmt(v) {
      const n = Number(v)
      return Number.isFinite(n) ? (n % 1 === 0 ? String(n) : n.toFixed(2)) : '0'
    },
    qtyClass(i) {
      const q = Number(i.quantity) || 0
      const safe = Number(i.safety_stock) || 0
      if (safe > 0) return q < safe ? 'lo' : (q < safe * 1.5 ? 'mid' : '')
      return q < 10 ? 'lo' : ''
    },
    clearKw() { this.kw = ''; this.reload() },
    async reload() {
      this.page = 1; this.hasMore = true; this.list = []
      await this.fetch()
    },
    async loadMore() {
      if (!this.hasMore || this.loading) return
      this.page += 1
      await this.fetch()
    },
    async fetch() {
      if (this.loading) return
      this.loading = true
      try {
        const params = { page: this.page, page_size: this.pageSize }
        if (this.kw.trim()) params.search = this.kw.trim()
        const r = await inventoryAPI.query(params)
        const rows = r.data?.list || []
        this.list = this.page === 1 ? rows : this.list.concat(rows)
        const total = r.data?.total
        this.hasMore = typeof total === 'number' ? this.list.length < total : rows.length >= this.pageSize
      } catch (e) {
        try { uni.showToast({ title: '加载失败', icon: 'none' }) } catch (_) {}
      } finally { this.loading = false }
    }
  }
}
</script>
<style scoped>
.pg { padding: 10px; }
.sb { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.si { flex: 1; height: 38px; background: #fff; border-radius: 8px; padding: 0 12px; font-size: 14px; border: 1px solid #e5e7eb; }
.clr { font-size: 13px; color: #4f7eff; padding: 0 4px; }
.cd { background: #fff; border-radius: 10px; padding: 12px; margin-bottom: 8px; box-shadow: 0 1px 3px rgba(0,0,0,.04); }
.r { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 4px; gap: 8px; }
.cn { font-size: 15px; font-weight: 600; color: #111827; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cq { font-size: 20px; font-weight: 700; color: #4f7eff; flex-shrink: 0; }
.cq.lo { color: #e4493f; }
.cq.mid { color: #d97706; }
.cu { font-size: 12px; color: #6b7280; margin-left: 3px; font-weight: 400; }
.cc { font-size: 12px; color: #9ca3af; }
.safe { font-size: 11px; color: #9ca3af; }
.cw { font-size: 12px; color: #6b7280; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.dot { margin: 0 4px; color: #d1d5db; }
.cs { font-size: 11px; color: #9ca3af; flex-shrink: 0; }
.em { text-align: center; color: #9ca3af; padding: 40px 0; }
.more { text-align: center; color: #c0c4cc; font-size: 12px; padding: 10px 0 16px; }
</style>