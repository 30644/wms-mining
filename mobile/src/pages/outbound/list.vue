<template>
  <view class="pg">
    <view class="cd" v-for="i in list" :key="i.id">
      <view class="r"><text class="no">{{ i.outbound_no }}</text><text class="st" :class="statusKey(i.status)">{{ sm[i.status] || i.status || '—' }}</text></view>
      <view class="r"><text class="mn">{{ i.material_name || i.recipient_department || '领用出库' }}</text><text class="qt">-{{ fmt(i.quantity || i.total_quantity) }} {{ i.unit || '' }}</text></view>
      <view class="r"><text class="tm">{{ (i.created_at || '').substring(0, 10) }}</text><text class="tm">{{ i.recipient || i.recipient_department || '' }}</text></view>
    </view>
    <view v-if="!list.length && !loading" class="em">暂无出库记录</view>
    <view v-if="list.length" class="more">{{ loading ? '加载中…' : (hasMore ? '上拉加载更多' : '没有更多了') }}</view>
  </view>
</template>
<script>
import { outboundAPI } from '@/api/services'
export default {
  data() {
    return {
      list: [], loading: false, hasMore: true, page: 1, pageSize: 20,
      sm: {
        draft: '草稿', pending_approval: '待审批', approved: '已审批',
        out_of_stock: '已出库', completed: '已完成', rejected: '已驳回', cancelled: '已作废'
      }
    }
  },
  onShow() { this.reload() },
  onReachBottom() { this.loadMore() },
  methods: {
    statusKey(s) {
      if (['draft'].includes(s)) return 'draft'
      if (['pending_approval'].includes(s)) return 'pending_approval'
      if (['approved'].includes(s)) return 'approved'
      if (['out_of_stock', 'completed'].includes(s)) return 'out_of_stock'
      if (['rejected'].includes(s)) return 'rejected'
      if (['cancelled'].includes(s)) return 'cancelled'
      return 'draft'
    },
    fmt(v) {
      const n = Number(v)
      return Number.isFinite(n) ? (n % 1 === 0 ? n : n.toFixed(2)) : '0'
    },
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
        const r = await outboundAPI.list({ page: this.page, page_size: this.pageSize })
        const rows = r.data?.list || []
        this.list = this.page === 1 ? rows : this.list.concat(rows)
        this.hasMore = rows.length >= this.pageSize
      } catch (e) {
        try { uni.showToast({ title: '加载失败', icon: 'none' }) } catch (_) {}
      } finally { this.loading = false }
    }
  }
}
</script>
<style scoped>
.pg { padding: 10px; }
.cd { background: #fff; border-radius: 10px; padding: 12px; margin-bottom: 8px; box-shadow: 0 1px 3px rgba(0,0,0,.04); }
.r { display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px; gap: 8px; }
.no { font-weight: 600; color: #111827; font-size: 14px; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.st { font-size: 11px; padding: 2px 6px; border-radius: 4px; flex-shrink: 0; }
.st.draft { background: #f3f4f6; color: #6b7280; }
.st.pending_approval { background: #fffbeb; color: #d97706; }
.st.approved { background: #f0fdfa; color: #0d9488; }
.st.out_of_stock { background: #f0f4ff; color: #4f7eff; }
.st.rejected { background: #fef2f2; color: #dc2626; }
.st.cancelled { background: #f9fafb; color: #9ca3af; }
.mn { font-size: 14px; color: #4b5563; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.qt { font-weight: 600; color: #ef4444; font-size: 14px; flex-shrink: 0; }
.tm { font-size: 11px; color: #9ca3af; }
.em { text-align: center; color: #9ca3af; padding: 30px 0; }
.more { text-align: center; color: #c0c4cc; font-size: 12px; padding: 10px 0 16px; }
</style>