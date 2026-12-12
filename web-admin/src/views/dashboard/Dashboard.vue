<template>
  <div class="dashboard">
    <!-- 欢迎横幅 -->
    <div class="welcome-banner">
      <div class="welcome-text">
        <h2>👋 欢迎回来，{{ userName }}</h2>
        <p>{{ greeting }}</p>
      </div>
      <div class="welcome-date">
        <div class="date">{{ currentDate }}</div>
        <div class="time">{{ currentTime }}</div>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card" v-for="s in stats" :key="s.label" @click="$router.push(s.path)" style="cursor:pointer">
        <div class="stat-icon" :style="{ background: s.bg }">
          <el-icon :size="24"><component :is="s.icon" /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-label">{{ s.label }}</div>
          <div class="stat-value">{{ s.value }}</div>
          <div class="stat-desc">{{ s.desc }} →</div>
        </div>
      </div>
    </div>

    <!-- 快捷操作 + 仓库分布 -->
    <div class="dashboard-grid">
      <div class="grid-left">
        <el-card class="action-card">
          <template #header>快捷操作</template>
          <div class="action-grid">
            <div v-for="action in quickActions" :key="action.label" class="action-item" @click="$router.push(action.path)">
              <el-icon :size="22" :color="action.color"><component :is="action.icon" /></el-icon>
              <span>{{ action.label }}</span>
            </div>
          </div>
        </el-card>
      </div>
      <div class="grid-right">
        <el-card class="pending-card">
          <template #header>
            <div class="card-header">
              <span>待办事项</span>
              <el-tag v-if="pendingCount > 0" type="danger" size="small">{{ pendingCount }}</el-tag>
            </div>
          </template>
          <div v-if="pendingItems.length === 0" class="empty-state">暂无待办事项 ✅</div>
          <div v-else class="pending-list">
            <div v-for="item in pendingItems" :key="item.id" class="pending-item" @click="$router.push(item.path)">
              <el-tag :type="item.tagType" size="small" effect="plain">{{ item.type }}</el-tag>
              <span class="pending-text">{{ item.title }}</span>
              <el-icon class="pending-arrow"><ArrowRight /></el-icon>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import { useStore } from "@/stores";
import {
  Box, ShoppingCart, Top, Bottom, Warning, Clock, ArrowRight,
  Edit, Document, Search, Folder, DataLine, Goods,
} from "@element-plus/icons-vue";
import { approvalAPI, inboundAPI, materialAPI, warehouseAPI } from "@/api/services";

export default {
  name: "Dashboard",
  components: {
    Box, ShoppingCart, Top, Bottom, Warning, Clock, ArrowRight,
    Edit, Document, Search, Folder, DataLine, Goods,
  },
  setup() {
    const store = useStore();
    const userName = computed(() => store.userName || "用户");
    const userRole = computed(() => store.userRole || "");

    // 时间
    const currentDate = ref("");
    const currentTime = ref("");
    let timer = null;

    const updateTime = () => {
      const now = new Date();
      const days = ["日", "一", "二", "三", "四", "五", "六"];
      currentDate.value = `${now.getFullYear()} 年 ${now.getMonth() + 1} 月 ${now.getDate()} 日 星期${days[now.getDay()]}`;
      currentTime.value = now.toLocaleTimeString("zh-CN", { hour12: false });
    };

    const greeting = computed(() => {
      const h = new Date().getHours();
      if (h < 6) return "夜深了，注意休息";
      if (h < 9) return "早上好，开启新的一天";
      if (h < 12) return "上午好，工作顺利";
      if (h < 14) return "中午好，记得午休";
      if (h < 18) return "下午好，继续保持";
      return "晚上好，辛苦了";
    });

    // 统计卡片（可点击跳转）
    const stats = ref([
      { label: "物料总数", value: "—", icon: "Goods", bg: "linear-gradient(135deg,#1a56db,#3b82f6)", desc: "全部物料", path: "/material/list" },
      { label: "待入库", value: "—", icon: "Bottom", bg: "linear-gradient(135deg,#16a34a,#22c55e)", desc: "审核通过待入库", path: "/inbound/list" },
      { label: "待审批", value: "—", icon: "Clock", bg: "linear-gradient(135deg,#ea580c,#f97316)", desc: "待我审批", path: "/approval" },
      { label: "库存预警", value: "—", icon: "Warning", bg: "linear-gradient(135deg,#dc2626,#ef4444)", desc: "低于安全库存", path: "/inventory/emergency" },
    ]);

    // 角色快捷操作
    const ROLE_ACTIONS = {
      super_admin: [
        { label: "用户管理", icon: "Edit", path: "/system/user", color: "#1a56db" },
        { label: "入库登记", icon: "Bottom", path: "/inbound/create", color: "#16a34a" },
        { label: "审批中心", icon: "DataLine", path: "/approval", color: "#ea580c" },
        { label: "库存查询", icon: "Search", path: "/inventory/dashboard", color: "#06b6d4" },
        { label: "数据报表", icon: "Document", path: "/report/dashboard", color: "#8b5cf6" },
        { label: "操作日志", icon: "Folder", path: "/system/log", color: "#f59e0b" },
      ],
      warehouse_manager: [
        { label: "入库登记", icon: "Bottom", path: "/inbound/create", color: "#16a34a" },
        { label: "出库领料", icon: "Top", path: "/outbound", color: "#1a56db" },
        { label: "库存盘点", icon: "Box", path: "/inventory/check", color: "#06b6d4" },
        { label: "审批中心", icon: "DataLine", path: "/approval", color: "#ea580c" },
        { label: "调拨管理", icon: "Folder", path: "/transfer/list", color: "#f59e0b" },
        { label: "数据报表", icon: "Document", path: "/report/dashboard", color: "#8b5cf6" },
      ],
      warehouse_operator: [
        { label: "入库登记", icon: "Bottom", path: "/inbound/create", color: "#16a34a" },
        { label: "出库领料", icon: "Top", path: "/outbound", color: "#1a56db" },
        { label: "库存盘点", icon: "Box", path: "/inventory/check", color: "#06b6d4" },
        { label: "报废退库", icon: "Delete", path: "/scrap", color: "#dc2626" },
        { label: "库存调拨", icon: "Folder", path: "/transfer/list", color: "#f59e0b" },
        { label: "库存查询", icon: "Search", path: "/inventory/dashboard", color: "#8b5cf6" },
      ],
      employee: [
        { label: "领料申请", icon: "Edit", path: "/request/create", color: "#8b5cf6" },
        { label: "库存查询", icon: "Search", path: "/inventory/dashboard", color: "#06b6d4" },
        { label: "我的申请", icon: "Document", path: "/request", color: "#f59e0b" },
      ],
      default: [
        { label: "库存查询", icon: "Search", path: "/inventory/dashboard", color: "#06b6d4" },
      ],
    };
    const quickActions = computed(() => {
      return ROLE_ACTIONS[userRole.value] || ROLE_ACTIONS.default;
    });

    // 待办
    const pendingItems = ref([]);
    const pendingCount = computed(() => pendingItems.length);

    const fetchStats = async () => {
      try {
        // 物料总数
        const matRes = await materialAPI.list({ page_size: 1 });
        stats.value[0].value = matRes.data?.total || "—";

        // 待入库数（审核通过待入库）
        const inboundRes = await inboundAPI.list({ status: "approved", page_size: 1 });
        stats.value[1].value = inboundRes.data?.total || 0;

        // 待审批数
        const approvalRes = await approvalAPI.getPendingList({ page_size: 1 });
        stats.value[2].value = approvalRes.data?.total || 0;

        // 库存预警数
        const emergencyRes = await materialAPI.emergency();
        stats.value[3].value = emergencyRes.data?.total || 0;
      } catch (e) {
        console.error('Dashboard stats error:', e);
      }
    };

    // 仓库分布
    const warehouseDist = ref([]);

    const cellStatus = (cell) => {
      if (!cell.active) return 'off'
      if (cell.usage >= 80) return 'full'
      if (cell.usage >= 20) return 'partial'
      return 'free'
    }

    const fetchWarehouseDist = async () => {
      try {
        const whRes = await warehouseAPI.list();
        const warehouses = whRes.data?.list || [];
        const dist = [];
        for (const wh of warehouses) {
          try {
            const locRes = await warehouseAPI.getLocations(wh.id);
            const locs = (locRes.data?.list || []).map(l => ({
              ...l,
              usage: l.capacity > 0 ? Math.round((l.used_space || 0) / l.capacity * 100) : 0,
            }));
            const totalCap = locs.reduce((s, l) => s + (l.capacity || 0), 0);
            const totalUsed = locs.reduce((s, l) => s + (l.used_space || 0), 0);
            const utilization = totalCap > 0 ? Math.round(totalUsed / totalCap * 100) : 0;
            const freeCount = locs.filter(l => l.is_active !== false && (l.usage < 20)).length;
            dist.push({
              id: wh.id,
              name: wh.name || wh.warehouse_name,
              utilization,
              locationCount: locs.length,
              freeCount,
              cells: locs.map(l => ({
                code: l.code,
                active: l.is_active !== false,
                usage: l.usage,
              })),
            });
          } catch (e) {
            dist.push({
              id: wh.id,
              name: wh.name || wh.warehouse_name,
              utilization: 0,
              locationCount: 0,
              freeCount: 0,
              cells: [],
            });
          }
        }
        warehouseDist.value = dist;
      } catch (e) { /* ignore */ }
    };

    const fetchPending = async () => {
      const items = [];
      try {
        const apr = await approvalAPI.getPendingList({ page_size: 5 });
        const list = apr.data?.list || [];
        if (list.length > 0) {
          items.push({ id: "approval", title: `${list.length} 个单据待审批`, type: "审批", tagType: "danger", path: "/approval" });
        }
        const inb = await inboundAPI.list({ status: "approved", page_size: 5 });
        const inbTotal = inb.data?.total || 0;
        if (inbTotal > 0) {
          items.push({ id: "inbound", title: `${inbTotal} 个入库单待执行`, type: "入库", tagType: "warning", path: "/inbound/list" });
        }
        // 库存预警待补货
        const emg = await materialAPI.emergency();
        const emgList = emg.data?.list || [];
        const emgTotal = emg.data?.total || emgList.length;
        if (emgTotal > 0) {
          items.push({ id: "emergency", title: `${emgTotal} 个物料库存紧缺待补货`, type: "预警", tagType: "danger", path: "/inventory/emergency" });
        }
      } catch (e) {}
      pendingItems.value = items;
    };

    onMounted(() => {
      updateTime();
      timer = setInterval(updateTime, 1000);
      fetchStats();
      fetchPending();
      fetchWarehouseDist();
    });

    onBeforeUnmount(() => { if (timer) clearInterval(timer); });

    return {
      userName, greeting, currentDate, currentTime,
      stats, quickActions, pendingItems, pendingCount,
      warehouseDist, cellStatus,
    };
  },
};
</script>

<style scoped>
.dashboard { max-width: 1440px; }

/* 欢迎横幅 */
.welcome-banner {
  background: linear-gradient(135deg, #0c1222 0%, #152040 40%, #111827 100%);
  border-radius: 20px;
  padding: 32px 40px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  color: #fff;
  position: relative;
  overflow: hidden;
  box-shadow:
    0 8px 32px rgba(12,18,34,0.25),
    0 2px 4px rgba(12,18,34,0.1);
}
.welcome-banner::before {
  content: '';
  position: absolute;
  right: -30px; top: -30px;
  width: 240px; height: 240px;
  background: radial-gradient(circle, rgba(79,126,255,0.2), transparent 65%);
  border-radius: 50%;
}
.welcome-banner::after {
  content: '';
  position: absolute;
  right: 100px; bottom: -50px;
  width: 180px; height: 180px;
  background: radial-gradient(circle, rgba(124,111,247,0.12), transparent 65%);
  border-radius: 50%;
}
.welcome-text, .welcome-date { position: relative; z-index: 1; }
.welcome-text h2 { font-size: 22px; font-weight: 700; margin-bottom: 4px; }
.welcome-text p { font-size: 14px; color: rgba(255,255,255,0.65); }
.welcome-date { text-align: right; }
.date { font-size: 15px; font-weight: 500; margin-bottom: 2px; }
.time { font-size: 28px; font-weight: 700; font-variant-numeric: tabular-nums; letter-spacing: 2px; }

/* 统计卡片 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}
.stat-card {
  background: #fff;
  border-radius: 14px;
  padding: 22px 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.04);
  border: 1px solid #f1f5f9;
  transition: all 0.25s cubic-bezier(0.4,0,0.2,1);
  position: relative;
  overflow: hidden;
}
.stat-card::after {
  content: '';
  position: absolute;
  top: 0; right: 0;
  width: 4px; height: 100%;
  background: inherit;
  transition: width 0.25s ease;
}
.stat-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md, 0 4px 6px rgba(0,0,0,0.04), 0 2px 4px rgba(0,0,0,0.03)); }
.stat-card:hover::after { width: 5px; }
.stat-icon {
  width: 52px; height: 52px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(0,0,0,0.12);
  transition: transform 0.2s var(--ease-out, cubic-bezier(0.16,1,0.3,1));
}
.stat-card:hover .stat-icon { transform: scale(1.04); }
.stat-body { flex: 1; min-width: 0; }
.stat-label { font-size: 13px; color: #64748b; margin-bottom: 4px; font-weight: 500; }
.stat-value { font-size: 28px; font-weight: 700; color: #0f172a; line-height: 1.2; }
.stat-desc { font-size: 12px; color: #94a3b8; margin-top: 2px; }

/* 双栏布局 */
.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

/* 快捷操作 */
.action-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}
.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 24px 12px;
  border-radius: 12px;
  cursor: pointer;
  background: linear-gradient(135deg, #f8fafc, #f1f5f9);
  border: 1px solid #e2e8f0;
  transition: all 0.25s cubic-bezier(0.4,0,0.2,1);
  font-size: 13px;
  color: #475569;
  font-weight: 500;
}
.action-item:hover {
  background: linear-gradient(135deg, #eff6ff, #dbeafe);
  border-color: #93c5fd;
  color: #2563eb;
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(59,130,246,0.12);
}
.action-item:hover :deep(.el-icon) { transform: scale(1.12); }
.action-item :deep(.el-icon) { transition: transform 0.2s ease; }
.action-item:hover { background: #eff6ff; border-color: #bfdbfe; transform: translateY(-1px); }

/* 待办 */
.card-header { display: flex; align-items: center; gap: 8px; }
.pending-list { display: flex; flex-direction: column; gap: 4px; }
.pending-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.15s;
}
.pending-item:hover { background: #f8fafc; }
.pending-text { flex: 1; font-size: 14px; color: #1e293b; }
.pending-arrow { color: #94a3b8; font-size: 14px; }
.empty-state { padding: 32px 0; text-align: center; color: #94a3b8; font-size: 15px; }

/* 仓库分布图 */
.warehouse-dist-card { margin-top: 16px; }
.warehouse-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}
.warehouse-item {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.15s;
}
.warehouse-item:hover { border-color: #93c5fd; background: #eff6ff; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.06); }
.wh-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.wh-name { font-size: 15px; font-weight: 600; color: #1e293b; }
.wh-mini-grid {
  display: grid;
  grid-template-columns: repeat(10, 1fr);
  gap: 4px;
  margin-bottom: 12px;
}
.wh-cell {
  aspect-ratio: 1;
  border-radius: 3px;
  background: #e2e8f0;
}
.wh-cell.free { background: #67c23a; }
.wh-cell.partial { background: #e6a23c; }
.wh-cell.full { background: #f56c6c; }
.wh-cell.off { background: #c0c4cc; }
.wh-footer { display: flex; gap: 16px; font-size: 12px; color: #94a3b8; }

@media (max-width: 1200px) {
  .welcome-banner { padding: 22px 26px; }
  .welcome-text h2 { font-size: 19px; }
  .time { font-size: 24px; }
  .stat-card { padding: 16px; gap: 12px; }
  .stat-value { font-size: 24px; }
}
@media (max-width: 900px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .dashboard-grid { grid-template-columns: 1fr; }
  .action-grid { grid-template-columns: repeat(3, 1fr); }
}
@media (max-width: 600px) {
  .welcome-banner { flex-direction: column; gap: 10px; padding: 16px 20px; text-align: center; }
  .welcome-text h2 { font-size: 16px; }
  .time { font-size: 20px; }
  .stats-grid { grid-template-columns: 1fr 1fr; gap: 8px; }
  .stat-card { padding: 12px; }
  .stat-value { font-size: 20px; }
  .stat-icon { width: 36px; height: 36px; border-radius: 8px; }
  .action-item { padding: 14px 6px; font-size: 11px; }
}
</style>
