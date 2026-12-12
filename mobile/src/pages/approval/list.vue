<template>
  <view class="pg">
    <view class="seg">
      <view class="seg-i" :class="{ act: tab === 'pending' }" @click="switchTab('pending')">待我审批</view>
      <view class="seg-i" :class="{ act: tab === 'handled' }" @click="switchTab('handled')">已处理</view>
    </view>
    <view class="cd" v-for="i in list" :key="i.id">
      <view class="r">
        <text class="tp">{{ tm[i.type] || i.type || '审批' }}</text>
        <text class="st" :class="statusKey(i.status)">{{ label(i.status) }}</text>
      </view>
      <view class="r"><text class="no">{{ i.title || i.business_no }}</text></view>
      <view class="r" v-if="i.business_no && i.title !== i.business_no">
        <text class="sub">{{ i.business_no }}</text>
      </view>
      <view class="r"><text class="t">{{ (i.created_at || i.apply_date || '').substring(0, 10) }}</text><text class="t">{{ i.applicant_name || '' }}</text></view>
      <view class="bt" v-if="tab === 'pending'">
        <button class="bok" @click="act(i, 'approve')">通过</button>
        <button class="bno" @click="act(i, 'reject')">驳回</button>
      </view>
    </view>
    <view v-if="!list.length && !loading" class="em">{{ tab === 'pending' ? '暂无待审批事项' : '暂无已处理记录' }}</view>
    <view v-if="list.length" class="more">{{ loading ? '加载中…' : (hasMore ? '上拉加载更多' : '没有更多了') }}</view>
  </view>
</template>
<script>
import { approvalAPI } from '@/api/services'
export default {
  data() {
    return {
      tab: 'pending', list: [], loading: false, hasMore: true, page: 1, pageSize: 20,
      tm: { inbound: '入库审批', outbound: '出库审批', material_request: '领料审批', request: '领料审批', transfer: '调拨审批', scrap: '报废审批', purchase: '采购审批', return: '退料审批' },
      sm: {
        pending: '待审批', pending_team_leader: '待班长', pending_dept_leader: '待部门',
        pending_warehouse_outbound: '待出库', pending_approval: '待审批', pending_review: '待审核',
        pending_inbound_review: '待入库审核', approved: '已通过', completed: '已完成',
        rejected: '已驳回', leader_rejected: '已驳回', cancelled: '已作废'
      }
    }
  },
  onShow() { this.reload() },
  onReachBottom() { this.loadMore() },
  methods: {
    label(s) { return this.sm[s] || s || '—' },
    statusKey(s) {
      if (String(s || '').startsWith('pending')) return 'pending'
      if (['approved', 'completed'].includes(s)) return 'approved'
      if (['rejected', 'leader_rejected', 'cancelled'].includes(s)) return 'rejected'
      return 'pending'
    },
    switchTab(t) { if (this.tab !== t) { this.tab = t; this.reload() } },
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
        const params = { page: this.page, size: this.pageSize }
        params.status = this.tab === 'pending' ? 'pending' : 'approved'
        const r = await approvalAPI.list(params)
        const rows = r.data?.list || []
        this.list = this.page === 1 ? rows : this.list.concat(rows)
        this.hasMore = rows.length >= this.pageSize
      } catch (e) {
        try { uni.showToast({ title: '加载失败', icon: 'none' }) } catch (_) {}
      } finally { this.loading = false }
    },
    async act(i, a) {
      try {
        await approvalAPI.approve(i.id, { action: a, comment: a === 'approve' ? '同意' : '驳回' })
        uni.showToast({ title: a === 'approve' ? '已通过' : '已驳回' })
        this.reload()
      } catch (e) {
        uni.showToast({ title: (e && e.message) || '操作失败', icon: 'none' })
      }
    }
  }
}
</script>
<style scoped>
.pg { padding: 10px; }
.seg { display: flex; background: #fff; border-radius: 10px; padding: 4px; margin-bottom: 10px; }
.seg-i { flex: 1; text-align: center; padding: 8px 0; font-size: 13px; color: #6b7280; border-radius: 8px; }
.seg-i.act { background: #4f7eff; color: #fff; font-weight: 600; }
.cd { background: #fff; border-radius: 10px; padding: 12px; margin-bottom: 8px; box-shadow: 0 1px 3px rgba(0,0,0,.04); }
.r { display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px; gap: 8px; }
.tp { font-weight: 600; color: #111827; font-size: 14px; }
.st { font-size: 11px; padding: 2px 6px; border-radius: 4px; flex-shrink: 0; }
.st.pending { background: #fffbeb; color: #d97706; }
.st.approved { background: #f0fdfa; color: #0d9488; }
.st.rejected { background: #fef2f2; color: #dc2626; }
.no { font-size: 13px; color: #4b5563; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.sub { font-size: 11px; color: #9ca3af; }
.t { font-size: 11px; color: #9ca3af; }
.bt { display: flex; gap: 8px; margin-top: 8px; }
.bok { flex: 1; height: 34px; background: #4f7eff; color: #fff; border: none; border-radius: 6px; font-size: 14px; line-height: 34px; }
.bno { flex: 1; height: 34px; background: #f3f4f6; color: #6b7280; border: none; border-radius: 6px; font-size: 14px; line-height: 34px; }
.em { text-align: center; color: #9ca3af; padding: 30px 0; }
.more { text-align: center; color: #c0c4cc; font-size: 12px; padding: 10px 0 16px; }
</style>