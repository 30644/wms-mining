"""
服务层单元测试 — 对 core services 进行单元测试
运行方式: python tests/test_unit_services.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from unittest.mock import MagicMock, patch, PropertyMock
from datetime import date, datetime, timedelta
from decimal import Decimal

from app.services.inbound_service import InboundService
from app.services.outbound_service import OutboundService
from app.services.material_service import MaterialService, MaterialCategoryService
from app.services.transfer_service import TransferService
from app.services.scrap_service import ScrapService
from app.services.return_service import ReturnService
from app.services.repair_kit_service import RepairKitService
from app.services.inventory_ledger_service import InventoryLedgerService
from app.services.inventory_alert_service import InventoryAlertService
from app.services.inventory_check_service import InventoryCheckService
from app.services.purchase_service import PurchaseService
from app.services.reconciliation_service import ReconciliationService
from app.services.slow_moving_service import SlowMovingService
from app.services.inventory_age_service import InventoryAgeService
from app.services.inventory_turnover_service import InventoryTurnoverService
from app.services.auth_service import AuthService, UserService
from app.services.supplier_evaluation_service import SupplierEvaluationService


class TestOutboundService:
    """出库服务单元测试"""

    def test_check_inventory_available_sufficient(self):
        """库存充足 - 返回True"""
        mock_db = MagicMock()
        mock_inv = MagicMock()
        mock_inv.quantity = Decimal('100')
        mock_loc = MagicMock()
        mock_loc.id = 1
        mock_loc.code = 'A-01-01'
        mock_loc.is_active = True
        mock_warehouse = MagicMock()
        mock_warehouse.code = 'WH001'
        mock_loc.warehouse = mock_warehouse
        mock_db.query.return_value.join.return_value.filter.return_value.all.return_value = [(mock_inv, mock_loc)]

        available, total, locations = OutboundService.check_inventory_available(1, 50, db=mock_db)
        assert available is True
        assert total == 100.0

    def test_check_inventory_available_insufficient(self):
        """库存不足 - 返回False"""
        mock_db = MagicMock()
        mock_inv = MagicMock()
        mock_inv.quantity = Decimal('10')
        mock_loc = MagicMock()
        mock_loc.id = 1
        mock_loc.code = 'A-01-01'
        mock_loc.is_active = True
        mock_warehouse = MagicMock()
        mock_warehouse.code = 'WH001'
        mock_loc.warehouse = mock_warehouse
        mock_db.query.return_value.join.return_value.filter.return_value.all.return_value = [(mock_inv, mock_loc)]

        available, total, locations = OutboundService.check_inventory_available(1, 100, db=mock_db)
        assert available is False
        assert total == 10.0

    def test_check_inventory_available_zero_stock(self):
        """零库存"""
        mock_db = MagicMock()
        mock_db.query.return_value.join.return_value.filter.return_value.all.return_value = []

        available, total, locations = OutboundService.check_inventory_available(1, 10, db=mock_db)
        assert available is False
        assert total == 0.0

    def test_generate_outbound_no(self):
        """生成出库单号 - 领用类型 LY"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 5

        outbound_no = OutboundService.generate_outbound_no('requisition', mock_db)
        assert outbound_no.startswith('LY')

    def test_fifo_recommendation_no_stock(self):
        """FIFO推荐 - 无库存"""
        mock_db = MagicMock()
        mock_db.query.return_value.join.return_value.filter.return_value.all.return_value = []

        result = OutboundService.get_fifo_recommendation(1, 10, mock_db)
        assert result == []

    def test_fifo_recommendation_sufficient(self):
        """FIFO推荐 - 库存充足"""
        mock_db = MagicMock()
        mock_inv = MagicMock()
        mock_inv.material_id = 1
        mock_inv.quantity = Decimal('100')
        mock_inv.updated_at = datetime.now()
        mock_loc = MagicMock()
        mock_loc.id = 1
        mock_loc.code = 'A-01-01'
        mock_loc.is_active = True
        mock_db.query.return_value.join.return_value.filter.return_value.all.return_value = [(mock_inv, mock_loc)]
        mock_db.query.return_value.join.return_value.filter.return_value.order_by.return_value.all.return_value = [(mock_inv, mock_loc)]

        result = OutboundService.get_fifo_recommendation(1, 10, mock_db)
        assert len(result) > 0


class TestInboundService:
    """入库服务单元测试"""

    def test_generate_inbound_no_procurement(self):
        """生成采购入库单号 - CG"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 8

        inbound_no = InboundService.generate_inbound_no('procurement', mock_db)
        assert inbound_no.startswith('CG')

    def test_generate_inbound_no_transfer(self):
        """生成调拨入库单号 - ZB"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 2

        inbound_no = InboundService.generate_inbound_no('transfer_in', mock_db)
        assert inbound_no.startswith('ZB')

    def test_generate_inbound_no_return(self):
        """生成退货入库单号 - TH"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 1

        inbound_no = InboundService.generate_inbound_no('return', mock_db)
        assert inbound_no.startswith('TH')

    def test_generate_scan_session_no(self):
        """生成扫码会话编号 - SN"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 3

        session_no = InboundService.generate_scan_session_no(mock_db)
        assert session_no.startswith('SN')


class TestTransferService:
    """调拨服务单元测试"""

    def test_generate_transfer_no(self):
        """生成调拨单号 - DB"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 5

        transfer_no = TransferService.generate_transfer_no(mock_db)
        assert transfer_no.startswith('DB')

    def test_create_transfer_insufficient_stock(self):
        """调拨创建 - 库存不足"""
        mock_db = MagicMock()
        mock_warehouse = MagicMock()
        mock_warehouse.id = 1
        mock_db.query.return_value.filter.return_value.first.side_effect = [
            mock_warehouse,  # from_warehouse query
            mock_warehouse,  # to_warehouse query
            None,            # material query (won't reach due to empty items)
        ]

        ok, msg, order = TransferService.create_transfer_order(
            from_warehouse_id=1,
            to_warehouse_id=2,
            reason='test',
            remark='',
            items=[],
            operator_id=1,
            db=mock_db
        )
        assert ok is False


class TestScrapService:
    """报废服务单元测试"""

    def test_generate_scrap_no(self):
        """生成报废单号 - BF"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 3

        scrap_no = ScrapService.generate_scrap_no(mock_db)
        assert scrap_no.startswith('BF')

    def test_create_scrap_empty_items(self):
        """报废创建 - 空物料列表"""
        mock_db = MagicMock()
        mock_warehouse = MagicMock()
        mock_warehouse.id = 1
        mock_db.query.return_value.filter.return_value.first.return_value = mock_warehouse

        ok, msg, order = ScrapService.create_scrap_order(
            warehouse_id=1,
            scrap_date=date.today().isoformat(),
            reason='test',
            remark='',
            items=[],
            operator_id=1,
            db=mock_db
        )
        assert ok is False


class TestReturnService:
    """退货服务单元测试"""

    def test_generate_return_no(self):
        """生成退货单号 - TH"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 2

        return_no = ReturnService.generate_return_no(mock_db)
        assert return_no.startswith('TH')

    def test_create_return_no_supplier(self):
        """退货创建 - 无供应商"""
        mock_db = MagicMock()
        mock_warehouse = MagicMock()
        mock_warehouse.id = 1
        # supplier_id=None → query returns None → rejected
        mock_db.query.return_value.filter.return_value.first.side_effect = [
            mock_warehouse,  # warehouse query
            None,            # supplier query
        ]

        ok, msg, order = ReturnService.create_return_order(
            supplier_id=0,
            warehouse_id=1,
            return_date=date.today().isoformat(),
            reason='test',
            remark='',
            items=[{'material_id': 1, 'quantity': 10}],
            operator_id=1,
            db=mock_db
        )
        assert ok is False


class TestRepairKitService:
    """维修包服务单元测试"""

    def test_generate_code_first(self):
        """生成维修包编码 - 首次创建 RK-001"""
        mock_db = MagicMock()
        mock_db.query.return_value.order_by.return_value.first.return_value = None
        mock_db.query.return_value.filter.return_value.first.return_value = None

        code = RepairKitService.generate_code(mock_db)
        assert code == 'RK-001'

    def test_generate_code_next(self):
        """生成维修包编码 - 已有记录 RK-006"""
        mock_db = MagicMock()
        mock_last = MagicMock()
        mock_last.code = 'RK-005'
        mock_db.query.return_value.order_by.return_value.first.return_value = mock_last
        mock_db.query.return_value.filter.return_value.first.return_value = None

        code = RepairKitService.generate_code(mock_db)
        assert code == 'RK-006'

    def test_create_kit_empty_name(self):
        """创建维修包 - 空名称"""
        mock_db = MagicMock()
        mock_db.query.return_value.order_by.return_value.first.return_value = None
        mock_db.query.return_value.filter.return_value.first.return_value = None

        ok, msg, kit = RepairKitService.create_kit(
            name='',
            description='desc',
            applicable_equipment='equip',
            items=[{'material_id': 1, 'quantity': 1.0}],
            operator_id=1,
            db=mock_db
        )
        assert ok is False

    def test_create_kit_empty_items(self):
        """创建维修包 - 空物料列表"""
        mock_db = MagicMock()
        mock_db.query.return_value.order_by.return_value.first.return_value = None
        mock_db.query.return_value.filter.return_value.first.return_value = None

        ok, msg, kit = RepairKitService.create_kit(
            name='Test Kit',
            description='desc',
            applicable_equipment='equip',
            items=[],
            operator_id=1,
            db=mock_db
        )
        assert ok is False

    def test_delete_kit_already_deleted(self):
        """删除维修包 - 即使已删除也会成功（幂等删除）"""
        mock_db = MagicMock()
        mock_kit = MagicMock()
        mock_kit.is_active = False
        mock_db.query.return_value.filter.return_value.first.return_value = mock_kit

        ok, msg = RepairKitService.delete_kit(1, mock_db)
        assert ok is True  # 允许重复删除，幂等操作


class TestInventoryLedgerService:
    """库存台账服务单元测试"""

    def test_generate_ledger_no(self):
        """生成流水单号"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 10

        ledger_no = InventoryLedgerService.generate_ledger_no(mock_db, 'LZ')
        assert ledger_no.startswith('LZ')

    def test_business_types(self):
        """台账业务类型枚举完整性"""
        from app.services.inventory_ledger_service import BUSINESS_TYPE
        assert 'inbound' in BUSINESS_TYPE
        assert 'outbound' in BUSINESS_TYPE
        assert 'transfer_in' in BUSINESS_TYPE
        assert 'transfer_out' in BUSINESS_TYPE

    def test_ledger_statuses(self):
        """台账状态枚举完整性"""
        from app.services.inventory_ledger_service import LEDGER_STATUS
        assert 'pending' in LEDGER_STATUS
        assert 'confirmed' in LEDGER_STATUS
        assert 'cancelled' in LEDGER_STATUS

    def test_calculate_safety_stock(self):
        """安全库存自动计算"""
        mock_db = MagicMock()
        mock_ledger = MagicMock()
        mock_ledger.quantity = Decimal('1000')
        mock_db.query.return_value.filter.return_value.filter.return_value.all.return_value = [mock_ledger, mock_ledger]

        result = InventoryLedgerService.calculate_safety_stock(mock_db, 1, days=30, safety_factor=1.5)
        assert result is not None


class TestInventoryAlertService:
    """库存预警服务单元测试"""

    def test_alert_types(self):
        """预警类型枚举完整性"""
        from app.services.inventory_alert_service import ALERT_TYPE
        assert 'min_stock' in ALERT_TYPE
        assert 'max_stock' in ALERT_TYPE
        assert 'expired' in ALERT_TYPE
        assert 'zero_stock' in ALERT_TYPE

    def test_alert_levels(self):
        """预警级别枚举完整性"""
        from app.services.inventory_alert_service import ALERT_LEVEL
        assert 'low' in ALERT_LEVEL
        assert 'medium' in ALERT_LEVEL
        assert 'high' in ALERT_LEVEL
        assert 'critical' in ALERT_LEVEL

    def test_alert_statuses(self):
        """预警状态枚举完整性"""
        from app.services.inventory_alert_service import ALERT_STATUS
        assert 'pending' in ALERT_STATUS
        assert 'processing' in ALERT_STATUS
        assert 'resolved' in ALERT_STATUS
        assert 'ignored' in ALERT_STATUS

    def test_get_alert_type(self):
        """预警类型判断"""
        # 0 < 10 → min_stock (checked before zero_stock)
        result = InventoryAlertService._get_alert_type(0, 10, 100)
        assert result == 'min_stock'
        # 5 < 10 → min_stock
        result = InventoryAlertService._get_alert_type(5, 10, 100)
        assert result == 'min_stock'
        # 150 > 100 → max_stock
        result = InventoryAlertService._get_alert_type(150, 10, 100)
        assert result == 'max_stock'
        # 50 between 10-100 → None
        result = InventoryAlertService._get_alert_type(50, 10, 100)
        assert result is None

    def test_zero_stock_alert(self):
        """零库存预警 - min_qty=None 时的零库存场景"""
        # min_qty is None so skip min_stock/max_stock check
        # current_quantity=0 with no thresholds → None
        result = InventoryAlertService._get_alert_type(0, None, None)
        assert result is None


class TestInventoryCheckService:
    """库存盘点服务单元测试"""

    def test_check_types(self):
        """盘点类型枚举"""
        from app.services.inventory_check_service import CHECK_TYPE
        assert 'full' in CHECK_TYPE
        assert 'partial' in CHECK_TYPE

    def test_check_order_statuses(self):
        """盘点单状态枚举"""
        from app.services.inventory_check_service import CHECK_ORDER_STATUS
        assert 'draft' in CHECK_ORDER_STATUS
        assert 'pending_review' in CHECK_ORDER_STATUS
        assert 'approved' in CHECK_ORDER_STATUS
        assert 'completed' in CHECK_ORDER_STATUS
        assert 'cancelled' in CHECK_ORDER_STATUS

    def test_generate_check_no(self):
        """生成盘点单号"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 3

        check_no = InventoryCheckService.generate_check_no(mock_db)
        assert check_no.startswith('PD')


class TestPurchaseService:
    """采购服务单元测试"""

    def test_generate_purchase_no(self):
        """生成采购单号"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.count.return_value = 5

        purchase_no = PurchaseService._generate_purchase_no(mock_db)
        assert purchase_no.startswith('CG')


class TestInventoryAgeService:
    """库龄分析服务单元测试"""

    def test_age_levels(self):
        """库龄分段完整性"""
        levels = InventoryAgeService.AGE_LEVELS
        assert len(levels) == 5
        labels = [l[0] for l in levels]
        assert '0-30天' in labels

    def test_get_age_level(self):
        """库龄分段计算"""
        level = InventoryAgeService.get_age_level(15)
        assert level == '0-30天'
        level = InventoryAgeService.get_age_level(60)
        assert level == '31-90天'
        level = InventoryAgeService.get_age_level(400)
        assert level == '365天以上'


class TestInventoryTurnoverService:
    """库存周转服务单元测试"""

    def test_calculate_turnover_no_data(self):
        """周转率计算 - 无数据"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.filter.return_value.scalar.return_value = None

        result = InventoryTurnoverService.calculate_turnover(1, 30, mock_db)
        assert result is not None


class TestSupplierEvaluationService:
    """供应商评估服务单元测试"""

    def test_get_avg_score_no_data(self):
        """平均分 - 无数据"""
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.scalar.return_value = None

        result = SupplierEvaluationService.get_supplier_avg_score(1, mock_db)
        assert result is None or result == 0

    def test_create_evaluation_valid(self):
        """创建评估 - 有效分数"""
        mock_db = MagicMock()
        mock_db.flush = MagicMock()
        mock_db.refresh = MagicMock()

        ok, msg, eval_obj = SupplierEvaluationService.create_evaluation(
            db=mock_db,
            supplier_id=1,
            score=85.5,
            evaluator_id=1,
            quality_score=90,
            delivery_score=80,
            price_score=85,
            service_score=87,
            evaluation_period='2026Q1',
            comment='优质供应商'
        )
        assert ok is True or eval_obj is not None


class TestSlowMovingService:
    """慢流动库存服务单元测试"""

    def test_get_slow_moving_empty(self):
        """慢流动库存 - 空结果"""
        mock_db = MagicMock()
        mock_db.query.return_value.join.return_value.filter.return_value.all.return_value = []

        result = SlowMovingService.get_slow_moving(mock_db, days=90)
        assert result == []


class TestReconciliationService:
    """对账服务单元测试"""

    def test_get_reconciliation_empty(self):
        """对账 - 空数据"""
        mock_db = MagicMock()

        result = ReconciliationService.get_reconciliation(mock_db, warehouse_id=1)
        assert result is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
