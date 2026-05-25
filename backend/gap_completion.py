import json
from typing import Dict, Any, List
from .llm_client import DoubaoSeed2LiteEngine


class GapCompletionEngine:
    def __init__(self):
        self.llm = DoubaoSeed2LiteEngine()
    
    async def complete_gaps(self, gap_analysis: Dict[str, Any], 
                          target_topic: str) -> Dict[str, Any]:
        gaps = gap_analysis.get("identified_gaps", [])
        completed_items = []
        
        for gap in gaps:
            strategy = gap.get("suggested_completion_strategy", "text")
            completed_item = await self._apply_completion_strategy(gap, strategy, target_topic)
            completed_items.append(completed_item)
        
        return {
            "completed_items": completed_items,
            "gap_count": len(gaps),
            "completion_summary": f"已补全 {len(completed_items)} 个素材缺口"
        }
    
    async def _apply_completion_strategy(self, gap: Dict[str, Any], strategy: str, target_topic: str) -> Dict[str, Any]:
        gap_type = gap.get("gap_type", "text")
        slot_name = gap.get("slot_name", "")
        
        if "subtitle" in strategy.lower() or "文案" in strategy:
            return await self._generate_subtitle_completion(gap, target_topic)
        elif "card" in strategy.lower() or "卡片" in strategy:
            return await self._generate_sales_card(gap, target_topic)
        elif "animation" in strategy.lower() or "动画" in strategy:
            return await self._generate_animation_template(gap, target_topic)
        else:
            return await self._generate_generic_completion(gap, target_topic)
    
    async def _generate_subtitle_completion(self, gap: Dict[str, Any], target_topic: str) -> Dict[str, Any]:
        prompt = f"为主题「{target_topic}」生成一段精彩的短视频字幕文案，适合用于{gap.get('slot_name', '关键段落')}，文字要简洁有力，抓人眼球。"
        messages = [{"role": "user", "content": prompt}]
        
        try:
            from .llm_client import VolcEngineLLMClient
            client = VolcEngineLLMClient()
            if self.llm.api_key_provided():
                resp = await client.chat_completion(
                    model_ep=self.llm.model_ep,
                    messages=messages, 
                    temperature=0.8
                )
                subtitle_text = resp["choices"][0]["message"]["content"].strip()
            else:
                subtitle_text = f"{target_topic} - {gap.get('slot_name', '精彩内容')}"
        except Exception:
            subtitle_text = f"{target_topic} - {gap.get('slot_name', '精彩内容')}"
        
        return {
            "gap_id": gap.get("slot_id"),
            "completion_type": "subtitle",
            "content": subtitle_text,
            "style": "viral_red_bounce"
        }
    
    async def _generate_sales_card(self, gap: Dict[str, Any], target_topic: str) -> Dict[str, Any]:
        return {
            "gap_id": gap.get("slot_id"),
            "completion_type": "sales_card",
            "content": {
                "title": f"{target_topic}",
                "subtitle": gap.get("slot_name", "核心卖点"),
                "highlight_color": "#FF4D4F"
            },
            "layout": "center"
        }
    
    async def _generate_animation_template(self, gap: Dict[str, Any], target_topic: str) -> Dict[str, Any]:
        return {
            "gap_id": gap.get("slot_id"),
            "completion_type": "dynamic_animation",
            "content": {
                "type": "gradient_background",
                "text": target_topic,
                "particle_effect": "sparkle"
            }
        }
    
    async def _generate_generic_completion(self, gap: Dict[str, Any], target_topic: str) -> Dict[str, Any]:
        return {
            "gap_id": gap.get("slot_id"),
            "completion_type": "text_overlay",
            "content": f"{target_topic} - {gap.get('slot_name', '精彩呈现')}"
        }
    
    async def generate_multiple_versions(self, base_svt: Dict[str, Any], target_topic: str) -> Dict[str, Any]:
        versions = {}
        version_types = ["high_click", "high_conversion", "high_rhythm", "high_quality"]
        
        for vtype in version_types:
            try:
                v_svt = await self.llm.generate_svt_json({}, {}, target_topic, version_type=vtype)
                versions[vtype] = v_svt
            except Exception:
                versions[vtype] = base_svt
        
        return versions
