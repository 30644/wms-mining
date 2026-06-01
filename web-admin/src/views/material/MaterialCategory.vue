// filepath: web-admin/src/views/material/MaterialCategory.vue
<template>
  <div class="material-category">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>物料分类管理</span>
          <el-button type="primary" @click="handleAdd">新增分类</el-button>
        </div>
      </template>

      <el-table
        :data="categoryList"
        row-key="id"
        :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
        border
      >
        <el-table-column prop="name" label="分类名称" width="200" sortable />
        <el-table-column prop="code" label="分类编码" width="150" sortable />
        <el-table-column prop="description" label="描述" sortable />
        <el-table-column prop="sort" label="排序" width="80" sortable />
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'启用',value:'active'},{text:'禁用',value:'inactive'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag
              :type="row.status === 'active' ? 'success' : 'info'"
              size="small"
            >
              {{ row.status === "active" ? "启用" : "禁用" }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)"
              >编辑</el-button
            >
            <el-button type="primary" link @click="handleAddChild(row)"
              >添加子分类</el-button
            >
            <el-button type="danger" link @click="handleDelete(row)"
              >删除</el-button
            >
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="上级分类" v-if="form.parent_id">
          <el-input v-model="parentName" disabled />
        </el-form-item>
        <el-form-item label="分类名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="分类编码" prop="code">
          <el-input v-model="form.code" placeholder="请输入分类编码" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" rows="3" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort" :min="0" />
        </el-form-item>
        <el-form-item label="验收员">
          <el-select v-model="form.inspector_role" placeholder="选择验收员角色（可选）" clearable style="width: 100%">
            <el-option label="电气验收员" value="electrical_inspector" />
            <el-option label="机械验收员" value="mechanical_inspector" />
            <el-option label="后勤验收员" value="logistics_inspector" />
            <el-option label="到货审核员（通用）" value="receiving_inspector" />
          </el-select>
          <div style="font-size: 12px; color: #909399; margin-top: 4px;">
            选择后，该分类的到货单将自动通知对应验收员审核
          </div>
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio label="active">启用</el-radio>
            <el-radio label="inactive">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { materialAPI } from "@/api/services";

export default {
  name: "MaterialCategory",
  setup() {
    const categoryList = ref([]);
    const dialogVisible = ref(false);
    const dialogTitle = ref("新增分类");
    const formRef = ref(null);
    const parentName = ref("");

    const form = reactive({
      id: null,
      parent_id: null,
      name: "",
      code: "",
      description: "",
      sort: 0,
      inspector_role: "",
      status: "active",
    });

    const rules = {
      name: [{ required: true, message: "请输入分类名称", trigger: "blur" }],
      code: [{ required: true, message: "请输入分类编码", trigger: "blur" }],
    };

    const loadData = async () => {
      try {
        const res = await materialAPI.getCategoryList();
        categoryList.value = res.data || [];
      } catch (error) {
        console.error("加载分类失败:", error);
      }
    };

    const handleAdd = () => {
      dialogTitle.value = "新增分类";
      Object.assign(form, {
        id: null,
        parent_id: null,
        name: "",
        code: "",
        description: "",
        sort: 0,
        inspector_role: "",
        status: "active",
      });
      parentName.value = "";
      dialogVisible.value = true;
    };

    const handleAddChild = (row) => {
      dialogTitle.value = "添加子分类";
      Object.assign(form, {
        id: null,
        parent_id: row.id,
        name: "",
        code: "",
        description: "",
        sort: 0,
        inspector_role: "",
        status: "active",
      });
      parentName.value = row.name;
      dialogVisible.value = true;
    };

    const handleEdit = (row) => {
      dialogTitle.value = "编辑分类";
      Object.assign(form, { ...row });
      parentName.value = row.parent_name || "";
      dialogVisible.value = true;
    };

    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm("确定要删除该分类吗？", "提示", {
          type: "warning",
        });
        await materialAPI.deleteCategory(row.id);
        ElMessage.success("删除成功");
        loadData();
      } catch (error) {
        if (error === "cancel") return;
        const msg = error?.response?.data?.detail || error?.response?.data?.message || error?.message || "";
        // 分类下有物料，询问是否级联删除
        if (msg.includes("存在")) {
          try {
            await ElMessageBox.confirm(
              "该分类下存在物料，是否同时删除所有物料？",
              "提示",
              { type: "warning", confirmButtonText: "同时删除" }
            );
            await materialAPI.deleteCategory(row.id, { params: { cascade: true } });
            ElMessage.success("删除成功");
            loadData();
          } catch (innerError) {
            if (innerError !== "cancel") {
              const innerMsg = innerError?.response?.data?.detail || innerError?.response?.data?.message || innerError?.message || "删除失败";
              ElMessage.error(innerMsg);
            }
          }
        } else {
          ElMessage.error(msg || "删除失败");
        }
      }
    };

    const handleSubmit = async () => {
      const valid = await formRef.value.validate().catch(() => false);
      if (!valid) return;

      try {
        if (form.id) {
          await materialAPI.updateCategory(form.id, form);
          ElMessage.success("更新成功");
        } else {
          await materialAPI.createCategory(form);
          ElMessage.success("创建成功");
        }
        dialogVisible.value = false;
        loadData();
      } catch (error) {
        const msg = error?.response?.data?.detail || error?.response?.data?.message || error?.message || (form.id ? "更新失败" : "创建失败");
        ElMessage.error(msg);
      }
    };

    onMounted(() => {
      loadData();
    });

    return {
      categoryList,
      dialogVisible,
      dialogTitle,
      formRef,
      form,
      rules,
      parentName,
      handleAdd,
      handleAddChild,
      handleEdit,
      handleDelete,
      handleSubmit,
    };
  },
};
</script>

<style scoped>
.material-category {
  padding: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
