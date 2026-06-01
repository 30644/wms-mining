"""
AI智能搜索服务
集成 DeepSeek API 实现物料同义词扩展和图片识别
（兼容 OpenAI API 格式）
"""
import base64
import io
from typing import List, Optional
from sqlalchemy.orm import Session

from app.config import AI_API_KEY, AI_API_URL, AI_MODEL, QWEN_API_KEY, QWEN_API_URL, QWEN_VL_MODEL
from app.utils.logger import logger


class AISearchService:
    """AI搜索服务，调用 DeepSeek API 进行语义扩展和图片识别"""

    @staticmethod
    def _call_deepseek(system_prompt: str, user_prompt: str, image_data: Optional[str] = None, max_tokens: int = 300, timeout: int = 30) -> Optional[str]:
        """调用 DeepSeek/OpenAI 兼容 API"""
        if not AI_API_KEY:
            logger.warning("AI_API_KEY 未配置，AI搜索不可用")
            return None

        try:
            import httpx

            headers = {
                "Authorization": f"Bearer {AI_API_KEY}",
                "content-type": "application/json",
            }

            content = [{"type": "text", "text": user_prompt}]
            if image_data:
                content.insert(0, {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}
                })

            payload = {
                "model": AI_MODEL,
                "max_tokens": max_tokens,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": content if image_data else user_prompt},
                ],
            }

            with httpx.Client(timeout=timeout) as client:
                resp = client.post(AI_API_URL, headers=headers, json=payload)
                resp.raise_for_status()
                result = resp.json()
                text = result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                return text

        except httpx.TimeoutException:
            logger.error("AI搜索超时")
            return None
        except httpx.HTTPStatusError as e:
            logger.error(f"AI搜索HTTP错误: {e.response.status_code} {e.response.text[:200]}")
            return None
        except Exception as e:
            logger.error(f"AI搜索异常: {str(e)}")
            return None

    @staticmethod
    def expand_search_query(query: str) -> List[str]:
        """
        扩展搜索关键词，返回同义词和相关词列表
        例如: "螺丝刀" → ["螺丝刀", "起子", "改锥", "螺丝批"]
        """
        system_prompt = "你是一个仓储物料管理的同义词专家。请根据用户输入的工具/物料名称，列出所有常见的中文同义词、别称和俗称。只返回逗号分隔的词列表，不要序号，不要其他任何文字。"

        user_prompt = f"请列出「{query}」的所有常见同义词和别称，包括原始词本身："

        result = AISearchService._call_deepseek(system_prompt, user_prompt)
        if not result:
            return [query]

        terms = [t.strip() for t in result.replace("，", ",").split(",") if t.strip()]
        if query not in terms:
            terms.insert(0, query)

        logger.info(f"AI扩展关键词: {query} → {terms}")
        return terms

    @staticmethod
    def identify_material_from_image(image_bytes: bytes) -> Optional[str]:
        """
        通过图片识别物料，返回识别的物料名称
        """
        try:
            image_b64 = base64.b64encode(image_bytes).decode("utf-8")
        except Exception as e:
            logger.error(f"图片编码失败: {str(e)}")
            return None

        system_prompt = "你是一个物料识别专家。请根据用户上传的图片，识别这是什么工具、零件或物料。只需要回复物料的标准中文名称，不要其他任何文字说明。"

        user_prompt = "请识别图中的物料，只回复标准中文名称："

        result = AISearchService._call_deepseek(system_prompt, user_prompt, image_data=image_b64)
        if not result:
            return None

        name = result.strip().strip('"').strip("'").strip("。")
        logger.info(f"AI图片识别结果: {name}")
        return name

    @staticmethod
    def identify_keywords_from_image(image_b64: str) -> Optional[List[str]]:
        """
        识别图片中的物料关键词。
        优先用 Qwen-VL 视觉模型；不可用时回退到服务端像素提取+DeepSeek推理。
        image_b64: base64编码的图片（不含 data:image/... 前缀）
        """
        # 1) 尝试 Qwen-VL 视觉模型
        if QWEN_API_KEY:
            try:
                import httpx

                headers = {
                    "Authorization": f"Bearer {QWEN_API_KEY}",
                    "Content-Type": "application/json",
                }

                payload = {
                    "model": QWEN_VL_MODEL,
                    "max_tokens": 100,
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是矿山/工业仓储物料识别专家。识别图片中是什么工具、零件、耗材或物料。只回复5个最可能的中文物料名称关键词，用逗号分隔，不要序号，不要其他文字。"
                        },
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}
                                },
                                {
                                    "type": "text",
                                    "text": "请识别图中是什么物料，给出5个关键词："
                                }
                            ]
                        }
                    ],
                }

                with httpx.Client(timeout=30) as client:
                    resp = client.post(QWEN_API_URL, headers=headers, json=payload)
                    resp.raise_for_status()
                    result = resp.json()
                    text = result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                    if text:
                        keywords = [kw.strip() for kw in text.replace("\n", ",").replace("，", ",").split(",") if kw.strip()][:5]
                        if keywords:
                            logger.info(f"Qwen-VL 识别关键词: {keywords}")
                            return keywords

            except Exception as e:
                logger.warning(f"Qwen-VL 不可用，回退像素推理: {str(e)[:100]}")

        # 2) 回退：服务端像素特征 + DeepSeek 文本推理
        logger.info("使用 DeepSeek 像素推理回退方案")
        return AISearchService._infer_keywords_from_pixels(image_b64)

    @staticmethod
    def _infer_keywords_from_pixels(image_b64: str) -> Optional[List[str]]:
        """服务端提取像素特征 + DeepSeek 文本推理 → 关键词（Qwen不可用时的回退方案）"""
        try:
            from PIL import Image

            img_bytes = base64.b64decode(image_b64)
            img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
            w_orig, h_orig = img.size
            size = 60
            img_small = img.resize((size, size))
            pixels = list(img_small.getdata())

            # 颜色统计
            color_buckets = {}
            total_brightness = 0
            brightnesses = []

            for r, g, b in pixels:
                rq, gq, bq = (r // 32) * 32, (g // 32) * 32, (b // 32) * 32
                k = f"{rq},{gq},{bq}"
                color_buckets[k] = color_buckets.get(k, 0) + 1
                br = (r + g + b) / 3
                total_brightness += br
                brightnesses.append(br)

            n = len(pixels)
            avg_brightness = total_brightness / n / 255
            bright_var = sum((v - total_brightness / n) ** 2 for v in brightnesses) / n / 65025

            top_colors = sorted(color_buckets.items(), key=lambda x: -x[1])[:5]
            color_descs = []
            for k, cnt in top_colors:
                parts = k.split(",")
                hex_c = f"#{int(parts[0]):02x}{int(parts[1]):02x}{int(parts[2]):02x}"
                color_descs.append(f"{hex_c}({cnt/n:.0%})")

            # 边缘密度 (简化Sobel, 在灰度图上)
            gray = [[0] * size for _ in range(size)]
            for i, (r, g, b) in enumerate(pixels):
                gray[i // size][i % size] = int((r + g + b) / 3)

            edge_count = 0
            for y in range(1, size - 1):
                for x in range(1, size - 1):
                    gx = abs(gray[y-1][x-1] + 2*gray[y][x-1] + gray[y+1][x-1]
                           - gray[y-1][x+1] - 2*gray[y][x+1] - gray[y+1][x+1])
                    gy = abs(gray[y-1][x-1] + 2*gray[y-1][x] + gray[y-1][x+1]
                           - gray[y+1][x-1] - 2*gray[y+1][x] - gray[y+1][x+1])
                    if (gx * gx + gy * gy) ** 0.5 > 30:
                        edge_count += 1
            edge_density = edge_count / ((size - 2) * (size - 2))

            aspect = w_orig / h_orig

            brightness_label = "浅色/白色" if avg_brightness > 0.7 else "中等亮度" if avg_brightness > 0.4 else "深色/暗色"
            texture_label = "纹理复杂/粗糙" if edge_density > 0.15 else "中等纹理" if edge_density > 0.05 else "纹理简单/光滑"
            shape_label = "横向长条形" if aspect > 1.5 else "纵向长条形" if aspect < 0.7 else "接近正方形" if 0.9 < aspect < 1.1 else "略宽" if aspect > 1.1 else "略高"

            features = (
                f"主色:{' '.join(color_descs)} "
                f"亮度:{brightness_label}({avg_brightness:.2f}) 亮度变化:{bright_var:.3f} "
                f"纹理:{texture_label}({edge_density:.3f}) "
                f"形状:{shape_label}({aspect:.2f}) "
                f"尺寸:{w_orig}x{h_orig}"
            )

            system_prompt = (
                "你是矿山/工业仓储物料识别专家。根据图片的颜色、亮度、纹理、形状等特征数据，"
                "推理这张照片拍摄的是什么工具、零件或物料。"
                "只回复5个最可能的中文物料名称关键词，用逗号分隔，不要序号，不要其他文字。"
            )
            user_prompt = f"图片特征数据：{features}\n\n请推理这是什么物料，给出5个关键词："

            result = AISearchService._call_deepseek(system_prompt, user_prompt, max_tokens=100)
            if not result:
                return None

            keywords = [kw.strip() for kw in result.replace("\n", ",").replace("，", ",").split(",") if kw.strip()][:5]
            logger.info(f"像素推理(DeepSeek回退): {features[:80]}... → {keywords}")
            return keywords

        except ImportError:
            logger.warning("Pillow 未安装，像素推理回退不可用")
            return None
        except Exception as e:
            logger.error(f"像素推理回退异常: {str(e)}")
            return None

    @staticmethod
    def cache_aliases(material_id: int, alias: str, db: Session):
        """缓存同义词到数据库，避免重复查询"""
        from app.models.catalog import MaterialAlias
        existing = db.query(MaterialAlias).filter(
            MaterialAlias.material_id == material_id,
            MaterialAlias.alias == alias
        ).first()
        if not existing:
            db.add(MaterialAlias(material_id=material_id, alias=alias))
            db.commit()


class AIPredictionService:
    """AI消耗预测服务，基于历史消耗数据预测未来消耗量"""

    @staticmethod
    def predict_consumption(prediction_input: dict, days: int) -> dict:
        """
        调用 DeepSeek 进行消耗预测，失败时回退到统计方法。

        返回结构：
        {
            "predictions": [{"material_id", "material_code", "material_name",
                             "specification", "unit", "current_qty", "previous_qty",
                             "predicted_qty", "confidence", "trend", "analysis"}],
            "summary": {"total_predicted", "overall_trend", "insights"},
            "ai_generated": bool
        }
        """
        if not AI_API_KEY:
            logger.warning("AI_API_KEY 未配置，使用统计回退")
            return AIPredictionService._fallback_prediction(prediction_input, days)

        try:
            system_prompt = """你是一个仓储物料消耗预测专家。根据历史消耗数据，预测未来一段时间的消耗量。

分析以下维度：
1. 趋势：消耗量是上升、下降还是持平
2. 周期性：是否存在明显的月度/周度周期
3. 异常：是否存在需要修正的异常峰值

对每个物料，输出：
- material_id: 物料ID（从输入中获取，必须原样返回）
- material_name: 物料名称
- predicted_qty: 预测消耗量（数字，保留1位小数）
- confidence: 置信度 high/medium/low（基于数据波动性和样本量）
- trend: 趋势方向 up/down/stable
- analysis: 简短分析（15字以内）

必须输出纯 JSON，不要 markdown 格式：
{"predictions":[],"summary":{"total_predicted":0,"overall_trend":"up","insights":""}}"""

            items = prediction_input.get('items', [])
            item_lines = []
            for item in items:
                weekly = item.get('weekly_data', [])
                weekly_str = ', '.join([f"第{w['week_index']}周={w['consumption']}" for w in weekly])
                item_lines.append(
                    f"ID={item.get('material_id')} | {item.get('material_name','?')} | {item.get('specification','-')} | "
                    f"{item.get('unit','-')} | "
                    f"当前={item.get('current_qty',0)} | 上期={item.get('previous_qty',0)} | "
                    f"变化={item.get('change_pct',0)}% | 周明细: {weekly_str}"
                )

            cp = prediction_input.get('current_period', {})
            pp = prediction_input.get('previous_period', {})
            change_pct = prediction_input.get('consumption_change_pct', 0)

            user_prompt = (
                f"请基于以下 {days} 天的历史数据，预测未来 {days} 天的物料消耗。\n\n"
                f"=== 周期概览 ===\n"
                f"当前周期（最近 {days} 天）：{cp.get('start','')[:10]} ~ {cp.get('end','')[:10]}\n"
                f"对比周期（前 {days} 天）：{pp.get('start','')[:10]} ~ {pp.get('end','')[:10]}\n"
                f"总消耗对比：当前 {cp.get('total_consumption',0)}，上期 {pp.get('total_consumption',0)}，变化 {change_pct}%\n\n"
                f"=== Top {len(item_lines)} 物料详情 ===\n" + "\n".join(item_lines) + "\n\n请输出 JSON 预测结果。"
            )

            logger.info(f"AI消耗预测请求: days={days}, items={len(items)}")
            result = AISearchService._call_deepseek(
                system_prompt, user_prompt,
                max_tokens=2000, timeout=60
            )

            if not result:
                logger.warning("AI预测返回空，使用统计回退")
                return AIPredictionService._fallback_prediction(prediction_input, days)

            parsed = AIPredictionService._parse_prediction_response(result, items)
            if parsed:
                parsed['ai_generated'] = True
                logger.info(f"AI预测成功: {len(parsed.get('predictions',[]))} 条物料")
                return parsed

            logger.warning("AI预测JSON解析失败，使用统计回退")
            return AIPredictionService._fallback_prediction(prediction_input, days)

        except Exception as e:
            logger.error(f"AI预测异常: {str(e)}，使用统计回退")
            return AIPredictionService._fallback_prediction(prediction_input, days)

    @staticmethod
    def _parse_prediction_response(text: str, fallback_items: list) -> Optional[dict]:
        """解析 AI 返回的 JSON，失败返回 None"""
        import re, json

        # 尝试直接解析
        text = text.strip()
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            # 尝试从 markdown 代码块中提取
            m = re.search(r'```(?:json)?\s*([\s\S]*?)```', text)
            if m:
                try:
                    data = json.loads(m.group(1).strip())
                except json.JSONDecodeError:
                    return None
            else:
                return None

        if not isinstance(data, dict):
            return None

        predictions = data.get('predictions', [])
        if not isinstance(predictions, list):
            return None

        # 验证并补充每个预测，支持按 material_id 或 material_name 匹配
        item_map = {i.get('material_id'): i for i in fallback_items}
        name_map = {}
        for i in fallback_items:
            if i.get('material_name'):
                name_map[i['material_name'].strip().lower()] = i

        validated = []
        for p in predictions:
            mid = p.get('material_id')
            fi = item_map.get(mid)
            # 如果没有 material_id，尝试按名称匹配
            if fi is None and p.get('material_name'):
                fi = name_map.get(p['material_name'].strip().lower())
            if fi is None:
                continue
            validated.append({
                'material_id': mid,
                'material_code': fi.get('material_code') if fi else p.get('material_code'),
                'material_name': fi.get('material_name') if fi else p.get('material_name'),
                'specification': fi.get('specification') if fi else p.get('specification'),
                'unit': fi.get('unit') if fi else p.get('unit'),
                'current_qty': float(fi.get('current_qty', 0)) if fi else 0,
                'previous_qty': float(fi.get('previous_qty', 0)) if fi else 0,
                'predicted_qty': float(p.get('predicted_qty', 0)),
                'confidence': str(p.get('confidence', 'medium')),
                'trend': str(p.get('trend', 'stable')),
                'analysis': str(p.get('analysis', '')),
            })

        summary = data.get('summary', {})
        if not isinstance(summary, dict):
            summary = {}

        return {
            'predictions': validated,
            'summary': {
                'total_predicted': float(summary.get('total_predicted', sum(p['predicted_qty'] for p in validated))),
                'overall_trend': str(summary.get('overall_trend', 'stable')),
                'insights': str(summary.get('insights', '')),
            },
        }

    @staticmethod
    def _fallback_prediction(prediction_input: dict, days: int) -> dict:
        """统计回退：基于增长率外推预测"""
        items = prediction_input.get('items', [])
        predictions = []
        total_predicted = 0.0

        for item in items:
            cur = float(item.get('current_qty', 0))
            prev = float(item.get('previous_qty', 0))
            change_pct = float(item.get('change_pct', 0))

            # 预测 = 当前 * (当前/上期) 增长率
            if prev > 0:
                rate = cur / prev
            else:
                rate = 1.1
            predicted = round(cur * rate, 1)

            # 置信度
            abs_change = abs(change_pct)
            if abs_change < 5:
                confidence = 'high'
            elif abs_change < 20:
                confidence = 'medium'
            else:
                confidence = 'low'

            # 趋势
            if change_pct > 10:
                trend = 'up'
            elif change_pct < -10:
                trend = 'down'
            else:
                trend = 'stable'

            analysis = f"{'上升' if trend=='up' else '下降' if trend=='down' else '持平'}趋势"

            predictions.append({
                'material_id': item.get('material_id'),
                'material_code': item.get('material_code'),
                'material_name': item.get('material_name'),
                'specification': item.get('specification'),
                'unit': item.get('unit'),
                'current_qty': cur,
                'previous_qty': prev,
                'predicted_qty': predicted,
                'confidence': confidence,
                'trend': trend,
                'analysis': analysis,
            })
            total_predicted += predicted

        return {
            'predictions': predictions,
            'summary': {
                'total_predicted': round(total_predicted, 1),
                'overall_trend': 'stable',
                'insights': '基于统计方法的回退预测（AI不可用）',
            },
            'ai_generated': False,
        }
