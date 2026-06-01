<template>
  <el-tag :type="tagType" :size="size" :effect="effect">
    {{ statusText }}
  </el-tag>
</template>

<script>
import { computed } from "vue";

export default {
  name: "StatusTag",
  props: {
    status: {
      type: String,
      required: true,
    },
    // 状态映射配置
    statusMap: {
      type: Object,
      default: () => ({}),
    },
    // 预设类型
    preset: {
      type: String,
      default: "default", // default, order, inventory, alert
    },
    size: {
      type: String,
      default: "small",
    },
    effect: {
      type: String,
      default: "light",
    },
  },
  setup(props) {
    // 默认状态映射
    const defaultMap = {
      draft: { text: "草稿", type: "info" },
      pending: { text: "待提交", type: "warning" },
      pending_review: { text: "待审核", type: "warning" },
      reviewing: { text: "审核中", type: "primary" },
      approved: { text: "已通过", type: "success" },
      rejected: { text: "已驳回", type: "danger" },
      completed: { text: "已完结", type: "primary" },
      cancelled: { text: "已作废", type: "info" },
      active: { text: "启用", type: "success" },
      inactive: { text: "停用", type: "info" },
      processing: { text: "处理中", type: "primary" },
      resolved: { text: "已解决", type: "success" },
      ignored: { text: "已忽略", type: "info" },
      pending_input: { text: "待录入", type: "warning" },
      inputed: { text: "已录入", type: "primary" },
      confirmed: { text: "已确认", type: "success" },
    };

    // 订单状态映射
    const orderMap = {
      draft: { text: "草稿", type: "info" },
      pending: { text: "待审核", type: "warning" },
      approved: { text: "已审核", type: "success" },
      rejected: { text: "已驳回", type: "danger" },
      completed: { text: "已完成", type: "primary" },
      cancelled: { text: "已取消", type: "info" },
    };

    // 库存预警映射
    const alertMap = {
      pending: { text: "待处理", type: "danger" },
      processing: { text: "处理中", type: "warning" },
      resolved: { text: "已解决", type: "success" },
      ignored: { text: "已忽略", type: "info" },
    };

    const getMap = () => {
      if (Object.keys(props.statusMap).length > 0) {
        return props.statusMap;
      }
      switch (props.preset) {
        case "order":
          return orderMap;
        case "alert":
          return alertMap;
        default:
          return defaultMap;
      }
    };

    const statusText = computed(() => {
      const map = getMap();
      return map[props.status]?.text || props.status;
    });

    const tagType = computed(() => {
      const map = getMap();
      return map[props.status]?.type || "info";
    });

    return { statusText, tagType };
  },
};
</script>
