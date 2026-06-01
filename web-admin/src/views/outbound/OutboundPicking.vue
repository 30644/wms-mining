<template>
  <div class="picking-container">
    <el-card v-if="!currentOrder">
      <template #header>
        <div class="card-header">
          <span>待拣货列表</span>
          <el-button @click="loadOrders" :loading="loading">刷新</el-button>
        </div>
      </template>
      <div class="order-list">
        <div
          v-for="order in orders"
          :key="order.id"
          class="order-card"
          @click="selectOrder(order)"
        >
          <div class="order-header">
            <span class="order-no">{{ order.outbound_no }}</span>
            <el-tag size="small" type="success">待拣货</el-tag>
          </div>
          <div class="order-info">
            <span>类型: {{ getTypeName(order.outbound_type) }}</span>
            <span>物料数: {{ order.item_count || order.items?.length || '-' }}</span>
          </div>
        </div>
        <el-empty v-if="!loading && orders.length === 0" description="暂无待拣货出库单" />
      </div>
    </el-card>

    <el-card v-else>
      <template #header>
        <div class="card-header">
          <el-button @click="currentOrder = null" text>
            <el-icon><ArrowLeft /></el-icon> 返回
          </el-button>
          <span>{{ currentOrder.outbound_no }}</span>
          <el-button type="success" @click="handleComplete" :loading="completing">完成拣货</el-button>
        </div>
      </template>

      <div class="scan-bar">
        <el-input
          v-model="scanCode"
          placeholder="扫描物料编码"
          size="large"
          clearable
          @keyup.enter="handleScan"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button @click="handleScan">核验</el-button>
          </template>
        </el-input>
      </div>

      <div class="order-detail">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="单号">{{ currentOrder.outbound_no }}</el-descriptions-item>
          <el-descriptions-item label="类型">{{ getTypeName(currentOrder.outbound_type) }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag size="small" type="success">待拣货</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ currentOrder.created_at }}</el-descriptions-item>
        </el-descriptions>
      </div>

      <el-alert
        v-if="pickPath.length > 0"
        :title="`共 ${pickPath.length} 项，按库位顺序拣货：${pickPath[0]?.location_code || ''} → ${pickPath[pickPath.length-1]?.location_code || ''}`"
        type="info"
        show-icon
        :closable="false"
        class="pick-path-alert"
      />

      <div v-if="lastVerifyResult" class="verify-result" :class="lastVerifyResult.matched ? 'success' : 'error'">
        <template v-if="lastVerifyResult.matched">
          <el-icon color="#67C23A"><CircleCheck /></el-icon>
          核验成功: {{ lastVerifyResult.material_name }} ({{ lastVerifyResult.material_code }})
        </template>
        <template v-else>
          <el-icon color="#F56C6C"><CircleClose /></el-icon>
          {{ lastVerifyResult.message || '核验失败' }}
        </template>
      </div>

      <el-table :data="orderItems" border stripe max-height="400">
        <el-table-column label="拣货顺序" width="80">
          <template #default="{ row }">
            <el-tag size="small" type="primary" effect="plain" round>{{ row.pick_sequence || '-' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="material_name" label="物料名称" min-width="150" />
        <el-table-column prop="location_code" label="库位" width="110">
          <template #default="{ row }">
            <span class="location-code">{{ row.location_code || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="编码" width="120">
          <template #default="{ row }">{{ row.material_code || '-' }}</template>
        </el-table-column>
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row._verified" type="success" size="small">已核验</el-tag>
            <el-tag v-else type="warning" size="small">待核验</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { ArrowLeft, Search, CircleCheck, CircleClose } from "@element-plus/icons-vue";
import { outboundAPI } from "@/api/services";

export default {
  name: "OutboundPicking",
  components: {},
  setup() {
    const loading = ref(false);
    const orders = ref([]);
    const currentOrder = ref(null);
    const orderItems = ref([]);
    const scanCode = ref("");
    const lastVerifyResult = ref(null);
    const completing = ref(false);
    const pickPath = ref([]);

    const getTypeName = (type) => {
      const map = {
        requisition: "领用出库",
        maintenance: "维修出库",
        transfer_out: "调拨出库",
        inventory_loss: "盘亏出库",
      };
      return map[type] || type;
    };

    const loadOrders = async () => {
      loading.value = true;
      try {
        const res = await outboundAPI.getPickingOrders({ page: 1, page_size: 50 });
        orders.value = res.data?.list || [];
      } catch (e) {
        ElMessage.error("加载待拣货列表失败");
      } finally {
        loading.value = false;
      }
    };

    const selectOrder = async (order) => {
      try {
        const res = await outboundAPI.getDetail(order.id);
        const detail = res.data || res;
        currentOrder.value = detail;
        // Build items list from OutboundOrderItem records
        const items = detail.items || [];
        orderItems.value = items.map((item) => ({
          ...item,
          material_name: item.material?.name || item.material_name || "",
          material_code: item.material?.code || item.material_code || "",
          _verified: false,
        }));
        if (orderItems.value.length === 0) {
          // Single-material mode: material_id directly on order
          orderItems.value = [{
            material_id: detail.material_id,
            material_name: detail.material_name || "",
            material_code: detail.material_code || "",
            quantity: detail.quantity,
            location_id: detail.location_id,
            _verified: false,
          }];
        }
        // 加载拣货路径
        try {
          const ppRes = await outboundAPI.getPickPath(order.id);
          const ppData = ppRes.data || ppRes;
          const ppItems = ppData.items || [];
          pickPath.value = ppItems;
          // 按拣货顺序排列 orderItems
          if (ppItems.length > 0) {
            const seqMap = {};
            ppItems.forEach((p, idx) => {
              const key = p.material_id + '-' + (p.location_id || '');
              seqMap[key] = { sequence: idx + 1, location_code: p.location_code };
            });
            orderItems.value = orderItems.value.map(item => {
              const key = item.material_id + '-' + (item.location_id || '');
              const match = seqMap[key];
              return {
                ...item,
                pick_sequence: match ? match.sequence : 99,
                location_code: match ? match.location_code : item.location_code
              };
            });
            orderItems.value.sort((a, b) => (a.pick_sequence || 99) - (b.pick_sequence || 99));
          }
        } catch (ppErr) {
          console.warn('加载拣货路径失败，使用默认顺序', ppErr);
        }
      } catch (e) {
        ElMessage.error("获取出库单详情失败");
      }
    };

    const handleScan = async () => {
      const code = scanCode.value.trim();
      if (!code) return;
      try {
        const res = await outboundAPI.verifyPickingItem(currentOrder.value.id, code);
        const data = res.data || res;
        lastVerifyResult.value = data;

        if (data.matched) {
          // Mark matching item as verified
          const item = orderItems.value.find(
            (i) => i.material_id === data.material_id
          );
          if (item) {
            item._verified = true;
          }
          scanCode.value = "";
        }
      } catch (e) {
        lastVerifyResult.value = { matched: false, message: e.message || "核验请求失败" };
      }
    };

    const handleComplete = async () => {
      const unchecked = orderItems.value.filter((i) => !i._verified);
      if (unchecked.length > 0) {
        try {
          await ElMessageBox.confirm(
            `还有 ${unchecked.length} 项未核验，确定完成拣货吗？`,
            "提示",
            { type: "warning" }
          );
        } catch {
          return;
        }
      }
      completing.value = true;
      try {
        await outboundAPI.completePicking(currentOrder.value.id);
        ElMessage.success("拣货完成，出库成功");
        currentOrder.value = null;
        orderItems.value = [];
        lastVerifyResult.value = null;
        loadOrders();
      } catch (e) {
        ElMessage.error(e.message || "完成拣货失败");
      } finally {
        completing.value = false;
      }
    };

    onMounted(() => {
      loadOrders();
    });

    return {
      loading,
      orders,
      currentOrder,
      orderItems,
      scanCode,
      lastVerifyResult,
      completing,
      pickPath,
      getTypeName,
      loadOrders,
      selectOrder,
      handleScan,
      handleComplete,
      ArrowLeft, Search, CircleCheck, CircleClose,
    };
  },
};
</script>

<style scoped>
.picking-container {
  max-width: 800px;
  margin: 0 auto;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.order-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.order-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.2s;
}
.order-card:hover {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.15);
}
.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.order-no {
  font-size: 16px;
  font-weight: 600;
}
.order-info {
  display: flex;
  gap: 16px;
  color: #909399;
  font-size: 14px;
}
.scan-bar {
  margin-bottom: 16px;
}
.verify-result {
  padding: 10px 16px;
  border-radius: 6px;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
}
.verify-result.success {
  background: #f0f9eb;
  color: #67c23a;
}
.verify-result.error {
  background: #fef0f0;
  color: #f56c6c;
}
.pick-path-alert {
  margin-bottom: 12px;
}
.location-code {
  font-family: 'Courier New', monospace;
  font-weight: 600;
  color: #409eff;
}
</style>
