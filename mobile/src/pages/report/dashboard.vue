<template>
  <view class="pg">
    <text class="tt">关键指标</text>
    <view class="sr">
      <view class="si" v-for="s in st" :key="s.l" @click="s.p && go(s.p)">
        <text class="sn">{{ s.v }}</text>
        <text class="sl">{{ s.l }}</text>
      </view>
    </view>

    <text class="tt">快捷报表</text>
    <view class="rl">
      <view class="ri" v-for="r in rp" :key="r.l" @click="go(r.p, r.pc)">
        <text class="rn">{{ r.l }}</text>
        <text class="ar">&gt;</text>
      </view>
    </view>
    <text class="hint">统计分析类报表请在电脑端「报表仪表盘 / 数据大屏」查看</text>
  </view>
</template>
<script>
import { materialAPI, reportAPI } from '@/api/services'
export default {
  data() {
    return {
      st: [
        { l: '物料总数', v: '-', p: '/pages/inventory/list' },
        { l: '库存总值', v: '-', p: '' },
        { l: '本月出库', v: '-', p: '/pages/outbound/list' },
        { l: '待办事项', v: '-', p: '/pages/approval/list' }
      ],
      rp: [
        { l: '库存查询', p: '/pages/inventory/list' },
        { l: '入库记录', p: '/pages/inbound/list' },
        { l: '出库记录', p: '/pages/outbound/list' },
        { l: '审批中心', p: '/pages/approval/list' },
        { l: '数据备份', p: '/pages/system/backup' },
        { l: '成本 / 出库分析', p: '', pc: true }
      ]
    }
  },
  onShow() { this.ld() },
  methods: {
    fmtMoney(v) {
      const n = Number(v) || 0
      if (Math.abs(n) >= 10000) return '¥' + (n / 10000).toFixed(1) + '万'
      return '¥' + Math.round(n)
    },
    async ld() {
      try {
        const [m, d] = await Promise.all([
          materialAPI.list({ page_size: 1 }).catch(() => null),
          reportAPI.dashboard().catch(() => null)
        ])
        this.st[0].v = m?.data?.total ?? '-'
        const dash = d?.data || {}
        this.st[1].v = dash.total_inventory_value != null ? this.fmtMoney(dash.total_inventory_value) : '-'
        this.st[2].v = dash.month_outbound_count != null ? dash.month_outbound_count + ' 单' : '-'
        const todo = (dash.pending_approvals || 0) + (dash.pending_purchases || 0) + (dash.pending_alerts || 0)
        this.st[3].v = todo
      } catch (e) {}
    },
    go(p, pc) {
      if (!p) {
        uni.showToast({ title: '请在电脑端查看', icon: 'none' })
        return
      }
      const tabs = ['/pages/dashboard/dashboard', '/pages/inventory/list', '/pages/inbound/list', '/pages/approval/list', '/pages/report/dashboard']
      tabs.includes(p) ? uni.switchTab({ url: p }) : uni.navigateTo({ url: p })
    }
  }
}
</script>
<style scoped>
.pg { padding: 12px; }
.tt { font-size: 14px; font-weight: 600; color: #111827; margin: 0 0 8px; display: block; }
.sr { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 16px; }
.si { background: #fff; border-radius: 10px; padding: 14px 10px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,.04); }
.sn { font-size: 20px; font-weight: 700; color: #4f7eff; display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.sl { font-size: 11.5px; color: #9ca3af; margin-top: 3px; display: block; }
.rl { background: #fff; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,.04); }
.ri { padding: 13px 14px; border-bottom: 1px solid #f3f4f6; display: flex; justify-content: space-between; align-items: center; }
.ri:last-child { border-bottom: none; }
.rn { font-size: 14px; color: #4b5563; }
.ar { color: #d1d5db; font-size: 16px; }
.hint { display: block; font-size: 11.5px; color: #b0b7c3; text-align: center; margin-top: 14px; }
</style>