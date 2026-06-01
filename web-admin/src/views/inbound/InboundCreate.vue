<template>
  <div class="inbound-create">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span class="card-title">{{ isEdit ? "编辑到货单" : "到货登记" }}</span>
          <div class="header-actions">
            <el-button @click="handleBack">返回</el-button>
            <el-button type="primary" @click="handleSave">保存</el-button>
            <el-button type="success" @click="handleSubmit">提交审核</el-button>
          </div>
        </div>
      </template>

      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px" size="default">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="入库类型" prop="inbound_type">
              <el-select v-model="form.inbound_type" placeholder="请选择入库类型" style="width: 100%">
                <el-option label="采购入库" value="procurement" />
                <el-option label="退货入库" value="return" />
                <el-option label="调拨入库" value="transfer_in" />
                <el-option label="其他入库" value="inventory_gain" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="供应商" prop="supplier_id">
              <el-select v-model="form.supplier_id" placeholder="请选择供应商" style="width: 100%" filterable>
                <el-option v-for="item in supplierList" :key="item.id" :label="item.supplier_name" :value="item.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="目标仓库" prop="warehouse_id">
              <el-select v-model="form.warehouse_id" placeholder="请选择仓库" style="width: 100%">
                <el-option v-for="item in warehouseList" :key="item.id" :label="item.warehouse_name || item.name" :value="item.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8" v-if="form.inbound_type === 'transfer_in'">
            <el-form-item label="源库房" prop="source_warehouse_id">
              <el-select v-model="form.source_warehouse_id" placeholder="请选择源库房" style="width: 100%">
                <el-option v-for="item in warehouseList" :key="item.id" :label="item.warehouse_name || item.name" :value="item.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="入库日期" prop="inbound_date">
              <el-date-picker v-model="form.inbound_date" type="date" placeholder="请选择日期" style="width: 100%" value-format="YYYY-MM-DD" />
            </el-form-item>
          </el-col>
          <el-col :span="8" v-if="form.inbound_type === 'procurement'">
            <el-form-item label=" ">
              <el-button type="warning" @click="toggleDirectIssue">
                {{ showDirectIssue ? '取消直领' : '越库直领' }}
              </el-button>
              <span style="margin-left: 6px; font-size: 13px; color: #909399">点击后显示直领数量列和领用人</span>
            </el-form-item>
          </el-col>
          <el-col :span="8" v-if="showDirectIssue">
            <el-form-item label="领用人" prop="direct_issue_recipient">
              <el-input v-model="form.direct_issue_recipient" placeholder="请输入领用人" clearable />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <!-- 扫码录入区 -->
      <div class="scan-section">
        <el-input
          ref="scanInputRef"
          v-model="scanCode"
          placeholder="扫描物料条码，自动填充到表格行，按回车确认"
          clearable
          @keyup.enter="handleScanCode()"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button @click="handleScanCode()" :loading="scanLoading">查询</el-button>
          </template>
        </el-input>
        <el-button type="success" :icon="Camera" :disabled="cameraStarting" @click="openCamera">
          {{ cameraStarting ? '启动中...' : '摄像头扫码' }}
        </el-button>
        <el-button type="warning" @click="handleImportClick" :loading="importLoading" style="margin-left: 8px">Excel导入</el-button>
        <input ref="fileInputRef" type="file" accept=".csv" style="display:none" @change="onImportFileChange" />
      </div>

      <!-- 匹配状态提示 -->
      <div v-if="scanMatchStatus" class="match-status-bar" :class="scanMatchStatus.type">
        <el-tag :type="scanMatchStatus.type === 'matched' ? 'success' : 'warning'" size="small" effect="dark">
          {{ scanMatchStatus.type === 'matched' ? '匹配' : '未匹配' }}
        </el-tag>
        <span>{{ scanMatchStatus.text }}</span>
      </div>

      <!-- 物料明细表格 -->
      <div class="items-section">
        <div class="items-header">
          <span class="items-title">
            <el-icon><Search /></el-icon> 物料明细
          </span>
          <el-button type="primary" size="small" @click="addRow">+ 添加行</el-button>
        </div>
        <el-table :data="form.items" border stripe style="width: 100%">
          <el-table-column type="index" label="#" width="50" />
          <el-table-column label="物料编码" width="160">
            <template #default="{ row, $index }">
              <el-input v-model="row.material_code" placeholder="扫码或输入" size="small" clearable @keyup.enter="handleRowCodeSearch($index)" @blur="handleRowCodeSearch($index)" />
            </template>
          </el-table-column>
          <el-table-column label="物料名称" min-width="200">
            <template #default="{ row, $index }">
              <el-autocomplete
                v-model="row.material_name"
                :fetch-suggestions="(q, cb) => materialNameSearch(q, cb)"
                placeholder="输入物料名称搜索"
                size="small"
                style="width: 100%"
                @select="(item) => fillRow($index, item)"
                value-key="material_name"
                clearable
              />
            </template>
          </el-table-column>
          <el-table-column label="规格型号" width="130">
            <template #default="{ row }">
              <el-input v-model="row.specification" placeholder="手动输入" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="单位" width="80">
            <template #default="{ row }">
              <el-input v-model="row.unit" placeholder="单位" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="到货数量" width="140">
            <template #default="{ row }">
              <div style="display: flex; align-items: center; gap: 4px;">
                <el-input-number v-model="row.arrival_qty" :min="1" :step="1" controls-position="right" style="flex: 1" size="small" @change="(val) => { if (row.direct_issue_qty > val) row.direct_issue_qty = val; }" />
                <span style="font-size: 13px; color: #606266; white-space: nowrap; min-width: 30px;">{{ row.unit || '件' }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="直领数量" width="140" v-if="showDirectIssue">
            <template #default="{ row }">
              <div style="display: flex; align-items: center; gap: 4px;">
                <el-input-number v-model="row.direct_issue_qty" :min="0" :max="row.arrival_qty" :step="1" controls-position="right" style="flex: 1" size="small" />
              </div>
            </template>
          </el-table-column>
          <el-table-column label="入库数量" width="120">
            <template #default="{ row }">
              <span style="font-size: 14px; font-weight: 500; color: #409eff;">{{ Math.max(0, (row.arrival_qty || 0) - (row.direct_issue_qty || 0)) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="批次号" width="140">
            <template #default="{ row }">
              <el-input v-model="row.batch_no" placeholder="可选" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="推荐库位" width="90">
            <template #default="{ row, $index }">
              <el-button
                type="info"
                link
                size="small"
                :disabled="!row.material_id"
                @click="showLocationRecommend($index)"
              >
                推荐
              </el-button>
              <el-tag v-if="row._recommendLocation" size="small" type="success" effect="plain" style="margin-left:4px">
                {{ row._recommendLocation }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="70" fixed="right">
            <template #default="{ $index }">
              <el-button type="danger" link size="small" :disabled="form.items.length <= 1" @click="removeRow($index)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        <div class="table-footer">
          <span class="item-count">共 {{ form.items.length }} 项</span>
        </div>
      </div>
    </el-card>

    <!-- 导入结果弹窗 -->
    <el-dialog v-model="importResultVisible" title="导入结果" width="600px">
      <div v-if="importResult">
        <el-alert
          :title="`导入完成: 成功 ${importResult.imported} 条, 失败 ${importResult.failed} 条`"
          :type="importResult.failed > 0 ? 'warning' : 'success'"
          show-icon
          style="margin-bottom: 16px"
        />
        <el-table v-if="importResult.errors && importResult.errors.length > 0" :data="importResult.errors" border max-height="300">
          <el-table-column prop="row" label="行号" width="80" />
          <el-table-column prop="error" label="错误信息" />
        </el-table>
      </div>
      <template #footer>
        <el-button type="primary" @click="importResultVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 摄像头扫码弹窗 -->
    <el-dialog v-model="cameraVisible" title="摄像头扫码" width="520px" :close-on-click-modal="false" @closed="stopCodeReader" class="camera-dialog" destroy-on-close>
      <div class="camera-container">
        <div ref="cameraReaderRef" class="camera-reader"></div>
        <p v-if="cameraStatus" class="camera-status">{{ cameraStatus }}</p>
      </div>
      <template #footer>
        <el-button @click="stopCodeReader">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 推荐库位弹窗 -->
    <el-dialog v-model="recommendVisible" title="推荐存放库位" width="700px">
      <div v-if="recommendLoading" style="text-align:center;padding:30px">加载中...</div>
      <div v-else-if="recommendData">
        <el-alert
          :title="`${recommendData.material_name} (${recommendData.material_code}) - ${recommendData.category_name || '未分类'} — 所需空间: ${recommendData.required_space} ${recommendData.volume_unit || 'm³'}`"
          type="info"
          show-icon
          style="margin-bottom:16px"
        />

        <h4 style="margin:0 0 8px;font-size:14px">单库位推荐</h4>
        <el-table :data="recommendData.single_recommendations" border size="small" max-height="300"
          @current-change="handleRecommendSelect"
          highlight-current-row
        >
          <el-table-column prop="location_code" label="库位" width="120" />
          <el-table-column prop="warehouse_name" label="仓库" width="120" />
          <el-table-column label="空间" width="200">
            <template #default="{ row }">
              <el-progress
                :percentage="row.capacity > 0 ? Math.round(row.used_space / row.capacity * 100) : 0"
                :stroke-width="14"
                :format="() => `${row.available_space}/${row.capacity} ${row.capacity_unit || 'm³'}`"
              />
            </template>
          </el-table-column>
          <el-table-column prop="score" label="评分" width="55" sortable />
          <el-table-column label="原因" min-width="150">
            <template #default="{ row }">
              <el-tag v-for="r in row.reasons" :key="r" size="small"
                :type="r === '曾存放此物料' ? 'warning' : r === '已有同类物料' ? 'success' : ''"
                style="margin:1px 2px">{{ r }}</el-tag>
            </template>
          </el-table-column>
        </el-table>

        <div v-if="recommendData.combined_recommendations.length" style="margin-top:16px">
          <h4 style="margin:0 0 8px;font-size:14px">组合推荐（单库位空间不足）</h4>
          <el-table :data="recommendData.combined_recommendations" border size="small">
            <el-table-column prop="location_codes" label="推荐库位">
              <template #default="{ row }">{{ row.location_codes.join(', ') }}</template>
            </el-table-column>
            <el-table-column prop="total_available" label="可用空间" width="100" />
            <el-table-column prop="reason" label="说明" min-width="200" />
          </el-table>
        </div>

        <div v-if="!recommendData.single_recommendations.length && !recommendData.combined_recommendations.length" style="text-align:center;padding:20px;color:#909399">
          无可推荐的库位，请先创建库位并设置容量
        </div>
      </div>
      <template #footer>
        <el-button @click="recommendVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmRecommendLocation" :disabled="!selectedRecommend">使用选中库位</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick } from "vue";
import { useRouter, useRoute } from "vue-router";
import { ElMessage } from "element-plus";
import { Search, Camera } from "@element-plus/icons-vue";
import { BrowserMultiFormatReader, DecodeHintType, BarcodeFormat } from "@zxing/library";
import { inboundAPI, warehouseAPI, materialAPI, supplierAPI } from "@/api/services";

let idCounter = 0;
const uid = () => ++idCounter;

export default {
  name: "InboundCreate",
  setup() {
    const router = useRouter();
    const route = useRoute();
    const formRef = ref();
    const isEdit = ref(false);
    const warehouseList = ref([]);
    const materialList = ref([]);
    const supplierList = ref([]);

    const createItem = () => ({
      _key: uid(),
      material_code: "",
      material_name: "",
      material_id: "",
      specification: "",
      unit: "",
      arrival_qty: 1,
      batch_no: "",
      direct_issue_qty: 0,
    });

    const showDirectIssue = ref(false);

    // 推荐库位
    const recommendVisible = ref(false);
    const recommendLoading = ref(false);
    const recommendData = ref(null);
    const recommendRowIndex = ref(-1);
    const selectedRecommend = ref(null);

    const showLocationRecommend = async (index) => {
      const item = form.items[index];
      if (!item.material_id) return;
      recommendRowIndex.value = index;
      recommendVisible.value = true;
      recommendLoading.value = true;
      recommendData.value = null;
      selectedRecommend.value = null;
      try {
        const res = await inboundAPI.recommendLocations({
          material_id: item.material_id,
          quantity: item.arrival_qty || 1,
          warehouse_id: form.warehouse_id || undefined,
        });
        recommendData.value = res.data;
      } catch (e) {
        ElMessage.error("获取推荐失败: " + (e.message || ""));
        recommendVisible.value = false;
      } finally {
        recommendLoading.value = false;
      }
    };

    const handleRecommendSelect = (row) => {
      selectedRecommend.value = row;
    };

    const confirmRecommendLocation = () => {
      if (!selectedRecommend.value) return;
      const item = form.items[recommendRowIndex.value];
      if (item) {
        item._recommendLocation = selectedRecommend.value.location_code;
        item._recommendLocationId = selectedRecommend.value.location_id;
        ElMessage.success(`已选择库位: ${selectedRecommend.value.location_code}`);
      }
      recommendVisible.value = false;
    };

    const toggleDirectIssue = () => {
      showDirectIssue.value = !showDirectIssue.value;
      if (!showDirectIssue.value) {
        form.direct_issue_recipient = "";
        form.items.forEach(item => { item.direct_issue_qty = 0; });
      } else {
        form.items.forEach(item => {
          if (!item.direct_issue_qty || item.direct_issue_qty === 0) {
            item.direct_issue_qty = item.arrival_qty;
          }
        });
      }
    };

    const form = reactive({
      inbound_type: "procurement",
      supplier_id: "",
      warehouse_id: "",
      source_warehouse_id: "",
      inbound_date: new Date().toISOString().split("T")[0],
      direct_issue_recipient: "",
      items: [createItem()],
    });

    const validateItems = (_r, _v, callback) => {
      if (!form.items || form.items.length === 0) {
        return callback(new Error("请至少添加一项物料"));
      }
      const allEmpty = form.items.every(
        (item) => !item.material_code?.trim() && !item.material_name?.trim()
      );
      if (allEmpty) {
        return callback(new Error("请至少填写一项物料的编码或名称"));
      }
      callback();
    };

    const rules = {
      inbound_type: [{ required: true, message: "请选择入库类型", trigger: "change" }],
      items: [{ validator: validateItems, trigger: "change" }],
      warehouse_id: [{ required: true, message: "请选择仓库", trigger: "change" }],
      inbound_date: [{ required: true, message: "请选择入库日期", trigger: "change" }],
    };

    const loadWarehouse = async () => {
      try {
        const res = await warehouseAPI.list();
        warehouseList.value = (res?.data?.list || res?.data || []);
      } catch (e) { console.error(e); }
    };

    const loadMaterial = async () => {
      try {
        const res = await materialAPI.list({ page: 1, page_size: 999 });
        materialList.value = (res?.data?.list || res?.data || []);
      } catch (e) { console.error(e); }
    };

    const loadSupplier = async () => {
      try {
        const res = await supplierAPI.list({ page: 1, page_size: 999 });
        supplierList.value = (res?.data?.list || res?.data || []);
      } catch (e) { console.error(e); }
    };

    // ========== 扫码填充 ==========

    const scanMatchStatus = ref(null);
    const scanCode = ref("");
    const scanLoading = ref(false);
    const scanInputRef = ref(null);

    const fillRow = (index, material) => {
      if (!material || index < 0 || index >= form.items.length) return;
      const row = form.items[index];
      row.material_id = material.id;
      row.material_name = material.material_name || material.name || "";
      row.material_code = material.material_code || material.code || "";
      row.specification = material.specification || "";
      row.unit = material.unit || "";
      scanMatchStatus.value = { type: "matched", text: `已匹配: ${row.material_name}` };
    };

    const materialNameSearch = (queryString, cb) => {
      const results = materialList.value
        .filter((m) => {
          const name = (m.material_name || m.name || "").toLowerCase();
          const code = (m.material_code || m.code || "").toLowerCase();
          const q = queryString.toLowerCase();
          return name.includes(q) || code.includes(q);
        })
        .map((m) => ({
          ...m,
          material_name: m.material_name || m.name,
          material_code: m.material_code || m.code,
        }));
      cb(results);
    };

    const findOrCreateRow = () => {
      const idx = form.items.findIndex(
        (item) => !item.material_code?.trim() && !item.material_name?.trim()
      );
      if (idx !== -1) return idx;
      form.items.push(createItem());
      return form.items.length - 1;
    };

    const handleScanCode = async (externalCode) => {
      const barcode = externalCode || scanCode.value.trim();
      if (!barcode) return;
      scanLoading.value = true;
      try {
        let material = materialList.value.find(
          (m) => m.material_code === barcode || m.code === barcode
        );
        if (!material) {
          const res = await materialAPI.getByCode(barcode);
          material = res.data;
        }
        if (material) {
          const idx = findOrCreateRow();
          fillRow(idx, material);
          scanCode.value = "";
          ElMessage.success(`已识别: ${material.material_name || material.name}`);
        } else {
          const idx = findOrCreateRow();
          form.items[idx].material_code = barcode;
          scanMatchStatus.value = { type: "unmatched", text: `条码 "${barcode}" 未匹配到物料，请手动输入` };
          scanCode.value = "";
          ElMessage.warning(`未匹配: 条码 "${barcode}" 未找到对应物料`);
        }
      } catch {
        const idx = findOrCreateRow();
        form.items[idx].material_code = barcode;
        scanMatchStatus.value = { type: "unmatched", text: `条码 "${barcode}" 未匹配到物料，请手动输入` };
        scanCode.value = "";
        ElMessage.warning(`未匹配: 条码 "${barcode}" 未找到对应物料`);
      } finally {
        scanLoading.value = false;
      }
    };

    const handleRowCodeSearch = (index) => {
      const row = form.items[index];
      if (!row || !row.material_code?.trim()) return;
      const material = materialList.value.find(
        (m) => m.material_code === row.material_code || m.code === row.material_code
      );
      if (material) {
        fillRow(index, material);
      } else {
        row.material_id = "";
        scanMatchStatus.value = { type: "unmatched", text: `编码 "${row.material_code}" 未匹配到物料` };
      }
    };

    // ========== 表格操作 ==========

    const addRow = () => form.items.push(createItem());
    const removeRow = (index) => { if (form.items.length > 1) form.items.splice(index, 1); };

    // ========== 摄像头扫码 ==========

    const cameraVisible = ref(false);
    const scanning = ref(false);
    const cameraStarting = ref(false);
    const cameraStatus = ref("");
    const cameraReaderRef = ref(null);
    let codeReader = null;
    let cameraStream = null;

    const openCamera = async () => {
      if (cameraStarting.value || scanning.value) return;
      cameraStarting.value = true;
      try {
        cameraStatus.value = "正在启动摄像头...";
        cameraStream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: "environment", width: { ideal: 640 }, height: { ideal: 480 } },
        });
        cameraVisible.value = true;
        await nextTick();
        startCodeReader();
      } catch (e) {
        cameraStatus.value = "";
        ElMessage.error("摄像头启动失败: " + (e.message || "请检查权限和连接"));
      } finally {
        cameraStarting.value = false;
      }
    };

    const startCodeReader = async () => {
      if (!cameraReaderRef.value || !cameraStream) return;
      try {
        cameraReaderRef.value.innerHTML = "";
        const video = document.createElement("video");
        video.setAttribute("playsinline", "true");
        video.setAttribute("autoplay", "true");
        video.style.width = "100%";
        video.style.height = "100%";
        video.style.objectFit = "cover";
        video.srcObject = cameraStream;
        cameraReaderRef.value.appendChild(video);

        await video.play();
        scanning.value = true;
        cameraStatus.value = "请对准二维码/条码";

        const hints = new Map();
        hints.set(DecodeHintType.POSSIBLE_FORMATS, [
          BarcodeFormat.QR_CODE, BarcodeFormat.CODE_128, BarcodeFormat.CODE_39,
          BarcodeFormat.EAN_13, BarcodeFormat.EAN_8, BarcodeFormat.UPC_A,
          BarcodeFormat.UPC_E, BarcodeFormat.ITF, BarcodeFormat.DATA_MATRIX,
        ]);
        hints.set(DecodeHintType.TRY_HARDER, true);
        codeReader = new BrowserMultiFormatReader(hints, 500);

        const decodeLoop = async () => {
          while (scanning.value && codeReader) {
            try {
              const result = await codeReader.decodeOnceFromVideoElement(video);
              if (result) {
                const text = result.getText();
                stopCodeReader();
                scanCode.value = text;
                await handleScanCode(text);
                return;
              }
            } catch { /* continue */ }
            await new Promise((r) => setTimeout(r, 300));
          }
        };
        decodeLoop();
      } catch (e) {
        cameraStatus.value = "解码器初始化失败";
      }
    };

    const stopCodeReader = () => {
      scanning.value = false;
      cameraVisible.value = false;
      if (codeReader) { try { codeReader.reset(); } catch {} codeReader = null; }
      if (cameraStream) { cameraStream.getTracks().forEach((t) => t.stop()); cameraStream = null; }
    };

    onBeforeUnmount(() => stopCodeReader());

    // ========== Excel导入 ==========

    const importResultVisible = ref(false);
    const importResult = ref(null);
    const fileInputRef = ref(null);
    const importLoading = ref(false);

    const handleImportClick = () => {
      fileInputRef.value?.click();
    };

    const onImportFileChange = async (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      importLoading.value = true;
      try {
        const formData = new FormData();
        formData.append("file", file);
        const res = await inboundAPI.importExcel(formData);
        importResult.value = res.data;
        importResultVisible.value = true;
        if ((res.data.imported || 0) > 0) {
          ElMessage.success(`成功导入 ${res.data.imported} 条`);
        }
      } catch (error) {
        const msg = error?.response?.data?.message || error.message || "导入失败";
        ElMessage.error(msg);
      } finally {
        importLoading.value = false;
        e.target.value = "";
      }
    };

    // ========== 提交保存 ==========

    const buildItemPayload = (item) => {
      const supplier = supplierList.value.find((s) => s.id === form.supplier_id)?.supplier_name || "";
      const srcWh = warehouseList.value.find((w) => w.id === form.source_warehouse_id);
      const sourceWarehouse = srcWh?.warehouse_name || srcWh?.name || "";
      const diQty = item.direct_issue_qty > 0 ? item.direct_issue_qty : 0;
      const payload = {
        inbound_type: form.inbound_type,
        quantity: item.arrival_qty,
        supplier: supplier || undefined,
        batch_info: item.batch_no || undefined,
        source_warehouse: sourceWarehouse || undefined,
        is_direct_issue: diQty > 0,
        direct_issue_quantity: diQty > 0 ? diQty : undefined,
        direct_issue_recipient: diQty > 0 ? (form.direct_issue_recipient || undefined) : undefined,
      };
      if (item.material_id) {
        payload.material_id = item.material_id;
      } else {
        payload.material_name_text = item.material_name || undefined;
        payload.specification_text = item.specification || undefined;
        payload.unit_text = item.unit || undefined;
      }
      return payload;
    };

    const getValidItems = () => form.items.filter(
      (item) => item.material_code?.trim() || item.material_name?.trim()
    );

    const checkDirectIssueRecipient = () => {
      if (form.items.some(item => item.direct_issue_qty > 0) && !form.direct_issue_recipient?.trim()) {
        ElMessage.warning("直领数量大于0时，必须填写领用人");
        return false;
      }
      return true;
    };

    const handleBack = () => router.back();

    const handleSave = async () => {
      try {
        await formRef.value.validate();
        const validItems = getValidItems();
        if (validItems.length === 0) { ElMessage.warning("请至少填写一项物料的编码或名称"); return; }
        if (!checkDirectIssueRecipient()) return;
        for (const item of validItems) {
          await inboundAPI.create(buildItemPayload(item));
        }
        ElMessage.success(`保存成功，共 ${validItems.length} 项`);
        router.push("/inbound/list");
      } catch (error) {
        if (error === "cancel") return;
        const msg = error?.response?.data?.message || error?.message || "保存失败";
        ElMessage.error(msg);
        console.error(error);
      }
    };

    const handleSubmit = async () => {
      try {
        await formRef.value.validate();
        const validItems = getValidItems();
        if (validItems.length === 0) { ElMessage.warning("请至少填写一项物料的编码或名称"); return; }
        if (!checkDirectIssueRecipient()) return;
        let successCount = 0;
        let failCount = 0;
        for (let i = 0; i < validItems.length; i++) {
          try {
            await inboundAPI.createAndSubmit(buildItemPayload(validItems[i]));
            successCount++;
          } catch (err) {
            failCount++;
            const errMsg = err?.response?.data?.detail || err?.response?.data?.message || err?.message || "提交失败";
            ElMessage.error(`第 ${i + 1} 项提交失败: ${errMsg}`);
            console.error(`第 ${i + 1} 项提交失败:`, err);
          }
        }
        if (successCount > 0) {
          ElMessage.success(`提交审核成功 ${successCount} 项${failCount > 0 ? `，${failCount} 项失败` : ""}`);
        } else {
          ElMessage.error("全部提交失败，请检查数据后重试");
        }
      } catch (error) {
        if (error === "cancel") return;
        const msg = error?.response?.data?.detail || error?.response?.data?.message || error?.message || "提交审核失败";
        ElMessage.error(msg);
        console.error(error);
      }
    };

    onMounted(() => {
      loadWarehouse();
      loadMaterial();
      loadSupplier();
      if (route.query.id) isEdit.value = true;
    });

    return {
      formRef, isEdit, form, rules,
      warehouseList, materialList, supplierList,
      handleBack, handleSave, handleSubmit,
      scanCode, scanLoading, scanInputRef, scanMatchStatus,
      handleScanCode, handleRowCodeSearch, addRow, removeRow,
      fillRow, materialNameSearch,
      Search, Camera,
      cameraVisible, cameraReaderRef, cameraStarting, cameraStatus,
      openCamera, stopCodeReader,
      importResultVisible, importResult, fileInputRef, importLoading,
      handleImportClick, onImportFileChange,
      showDirectIssue,
      toggleDirectIssue,
      recommendVisible, recommendData, recommendLoading,
      showLocationRecommend, handleRecommendSelect, confirmRecommendLocation,
    };
  },
};
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.card-title {
  font-size: 16px;
  font-weight: 600;
}
.header-actions {
  display: flex;
  gap: 8px;
}

/* 扫码区 */
.scan-section {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 20px;
  padding: 12px 16px;
  background: #f0f9ff;
  border: 1px solid #b3d8ff;
  border-radius: 6px;
}
.scan-section .el-input {
  flex: 1;
}

/* 匹配状态 */
.match-status-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 12px 0;
  padding: 6px 12px;
  background: #f5f7fa;
  border-radius: 4px;
  font-size: 13px;
  color: #606266;
}

/* 物料明细区域 */
.items-section {
  margin-top: 16px;
}
.items-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}
.items-title {
  font-size: 14px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 6px;
}
.table-footer {
  display: flex;
  justify-content: flex-end;
  padding: 8px 0;
}
.item-count {
  font-size: 13px;
  color: #909399;
}

/* 摄像头 */
.camera-container {
  display: flex;
  flex-direction: column;
  align-items: center;
}
.camera-reader {
  width: 100%;
  max-width: 480px;
  height: 360px;
  background: #000;
  border-radius: 8px;
  overflow: hidden;
}
.camera-reader video {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.camera-status {
  margin-top: 12px;
  color: #606266;
  font-size: 14px;
}

@media (max-width: 768px) {
  .camera-dialog { --el-dialog-width: 95vw !important; }
  .camera-dialog .el-dialog__body { padding: 12px; }
  .camera-reader { height: 60vh; max-height: 480px; }
}
@media (max-width: 480px) {
  .camera-dialog { --el-dialog-width: 100vw !important; margin: 0 !important; }
  .camera-dialog .el-dialog__header { padding: 12px 16px; }
  .camera-dialog .el-dialog__body { padding: 8px; }
  .camera-dialog .el-dialog__footer { padding: 8px 16px; }
  .camera-reader { height: 70vh; max-height: none; }
}
</style>
