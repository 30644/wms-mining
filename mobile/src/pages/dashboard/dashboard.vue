<template>
  <view class="pg">
    <view class="bn">
      <text class="g">你好, {{ un }}</text>
      <text class="r">{{ rl }}</text>
    </view>

    <view class="sg">
      <view class="sc" v-for="s in st" :key="s.l" @click="go(s.p)">
        <text class="sn" :class="{ danger: s.danger && Number(s.v) > 0 }">{{ s.v }}</text>
        <text class="sl">{{ s.l }}</text>
      </view>
    </view>

    <text class="tt">快捷操作</text>
    <view class="ag">
      <view class="ai" v-for="a in ac" :key="a.l" @click="go(a.p)">
        <text class="aic">{{ a.i }}</text>
        <text class="ail">{{ a.l }}</text>
      </view>
    </view>
  </view>
</template>
<script>
import { materialAPI, approvalAPI, inboundAPI } from '@/api/services'
const RM = { super_admin: '超级管理员', warehouse_manager: '库管领导', warehouse_operator: '库管' }
export default {
  data() {
    return {
      un: '', rl: '',
      st: [
        { l: '物料总数', v: '-', p: '/pages/inventory/list' },
        { l: '待我审批', v: '-', p: '/pages/approval/list', danger: true },
        { l: '库存预警', v: '-', p: '/pages/inventory/list', danger: true },
        { l: '今日入库', v: '-', p: '/pages/inbound/list' }
      ],
      ac: [
        { i: '📦', l: '库存查询', p: '/pages/inventory/list' },
        { i: '📥', l: '到货入库', p: '/pages/inbound/list' },
        { i: '📤', l: '出库领料', p: '/pages/outbound/list' },
        { i: '📝', l: '领料申请', p: '/pages/request/list' },
        { i: '✅', l: '审批中心', p: '/pages/approval/list' },
        { i: '📊', l: '数据报表', p: '/pages/report/dashboard' }
      ]
    }
  },
  onShow() { this.ld() },
  mounted() {
    const u = uni.getStorageSync('wms_user')
    if (u) {
      try {
        const ur = JSON.parse(u)
        this.un = ur.real_name || ur.username
        this.rl = RM[ur.role] || ur.role
      } catch (e) {}
    }
  },
  methods: {
    todayStr() {
      const d = new Date()
      const m = String(d.getMonth() + 1).padStart(2, '0')
      const day = String(d.getDate()).padStart(2, '0')
      return `${d.getFullYear()}-${m}-${day}`
    },
    async ld() {
      const today = this.todayStr()
      const [m, a, e, i] = await Promise.all([
        materialAPI.list({ page_size: 1 }).catch(() => null),
        approvalAPI.list({ page: 1, size: 1, status: 'pending' }).catch(() => null),
        materialAPI.emergency().catch(() => null),
        inboundAPI.list({ page: 1, page_size: 1, start_date: today, end_date: today }).catch(() => null)
      ])
      this.st[0].v = m?.data?.total ?? '-'
      this.st[1].v = a?.data?.total ?? '-'
      this.st[2].v = e?.data?.total ?? '-'
      this.st[3].v = i?.data?.total ?? '-'
    },
    go(p) {
      const tabs = ['/pages/dashboard/dashboard', '/pages/inventory/list', '/pages/inbound/list', '/pages/approval/list', '/pages/report/dashboard']
      tabs.includes(p) ? uni.switchTab({ url: p }) : uni.navigateTo({ url: p })
    }
  }
}
</script>
<style scoped>
.pg { padding: 12px; }
.bn { background: linear-gradient(135deg, #1e3a5f, #0f172a); border-radius: 14px; padding: 20px 16px; margin-bottom: 12px; color: #fff; }
.g { font-size: 18px; font-weight: 700; display: block; }
.r { font-size: 13px; color: rgba(255,255,255,.6); margin-top: 2px; display: block; }
.sg { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 12px; }
.sc { background: #fff; border-radius: 10px; padding: 12px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,.04); }
.sn { font-size: 22px; font-weight: 700; color: #111827; display: block; }
.sn.danger { color: #e4493f; }
.sl { font-size: 12px; color: #9ca3af; margin-top: 2px; display: block; }
.tt { font-size: 14px; font-weight: 600; color: #111827; margin-bottom: 8px; display: block; }
.ag { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; }
.ai { background: #fff; border-radius: 10px; padding: 14px 8px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,.04); }
.aic { font-size: 20px; display: block; margin-bottom: 4px; }
.ail { font-size: 11px; color: #4b5563; font-weight: 500; }
</style>