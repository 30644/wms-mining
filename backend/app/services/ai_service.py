"""
AI智能搜索服务
集成 DeepSeek API 实现物料同义词扩展和图片识别
（兼容 OpenAI API 格式）
"""
import base64
from typing import List, Optional
from sqlalchemy.orm import Session

from app.config import AI_API_KEY, AI_API_URL, AI_MODEL
from app.utils.logger import logger


class AISearchService:
    """AI搜索服务，调用 DeepSeek API 进行语义扩展和图片识别"""

    @staticmethod
    def _call_deepseek(system_prompt: str, user_prompt: str, image_data: Optional[str] = None) -> Optional[str]:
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
                "max_tokens": 300,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": content if image_data else user_prompt},
                ],
            }

            with httpx.Client(timeout=30) as client:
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

        terms = [t.strip() for t in result.split(",") if t.strip()]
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
