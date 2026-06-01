<template>
  <div class="inbound-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>到货入库</span>
          <el-button type="primary" @click="$router.push('/inbound/create')">新增入库单</el-button>
        </div>
      </template>
      <!-- 扫码执行入库 -->
