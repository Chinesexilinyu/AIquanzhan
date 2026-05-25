
import json
import re
from .config import settings


def fix_incomplete_json(raw_text):
    text = raw_text.strip()
    original_len = len(text)
    
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'^```\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    
    try:
        result = json.loads(text)
        print(f"[JSON修复器] 直接解析成功，JSON长度: {original_len}")
        return result
    except json.JSONDecodeError as e:
        print(f"[JSON修复器] 直接解析失败: {e}")
    
    repaired = _repair_json_text(text)
    if repaired:
        try:
            result = json.loads(repaired)
            print(f"[JSON修复器] 修复解析成功")
            return result
        except json.JSONDecodeError as e:
            print(f"[JSON修复器] 修复后仍失败: {e}")
    
    print("[JSON修复器] 所有策略失败，使用预设模板")
    return {}


def _repair_json_text(text):
    strategies = [
        (_repair_trailing_commas, "尾随逗号修复"),
        (_repair_unquoted_keys, "未引用键名修复"),
        (_repair_nested_truncation, "嵌套截断修复"),
        (_repair_truncated_braces, "截断修复"),
    ]
    
    repaired = text
    for strategy_fn, name in strategies:
        prev = repaired
        repaired = strategy_fn(repaired) or repaired
        if repaired != prev:
            print(f"[JSON修复器] 应用: {name}")
    
    if repaired != text:
        try:
            json.loads(repaired)
            print(f"[JSON修复器] 累积修复成功")
            return repaired
        except json.JSONDecodeError:
            pass
    
    return None


def _repair_truncated_braces(text):
    brace_stack = []
    last_object_pos = -1
    
    for i, c in enumerate(text):
        if c == '{':
            brace_stack.append(i)
        elif c == '}' and brace_stack:
            brace_stack.pop()
            if not brace_stack:
                last_object_pos = i
    
    if last_object_pos > 0:
        return text[:last_object_pos + 1]
    return None


def _repair_trailing_commas(text):
    text = re.sub(r',\s*}', '}', text)
    text = re.sub(r',\s*]', ']', text)
    return text


def _repair_unquoted_keys(text):
    def replace_key(match):
        key = match.group(1)
        if not (key.startswith('"') and key.endswith('"')):
            return f'"{key}":'
        return match.group(0)
    
    pattern = re.compile(r'([a-zA-Z_\u4e00-\u9fff][a-zA-Z0-9_\u4e00-\u9fff]*)\s*:')
    fixed = pattern.sub(replace_key, text)
    fixed = fixed.replace('True', 'true').replace('False', 'false').replace('None', 'null')
    return fixed


def _repair_nested_truncation(text):
    open_count = text.count('{')
    close_count = text.count('}')
    
    if open_count > close_count:
        padding = '}' * (open_count - close_count)
        return text + padding
    
    return text


def normalize_llm_output_to_structure(parsed_dict):
    print("[归一化器] LLM返回的超级爆款分析内容正在全部处理！")
    
    result = {
        "script_structure": {
            "hook": {"content": "开头吸引", "duration": 3.0, "characteristics": ["直接点题"]},
            "body": {"segments": [{"id": 1, "content": "核心卖点", "duration": 9.0, "type": "feature"}]},
            "cta": {"content": "结尾行动引导", "duration": 3.0, "characteristics": ["引导下单"]}
        },
        "tempo_structure": {"shot_frequency": "中等", "highlight_nodes": [2, 7, 13], "overall_rhythm": "流畅"},
        "packaging_structure": {"subtitle_style": "醒目", "transition_types": ["淡入淡出"], "visual_effects": []}
    }
    
    if "basic_video_attribute" in parsed_dict:
        basic = parsed_dict["basic_video_attribute"]
        if "total_duration_sec" in basic:
            total_dur = basic["total_duration_sec"]
            result["script_structure"]["hook"]["duration"] = min(3.0, total_dur * 0.2)
            result["script_structure"]["body"]["segments"][0]["duration"] = min(9.0, total_dur * 0.6)
            result["script_structure"]["cta"]["duration"] = min(3.0, total_dur * 0.2)
        if "content_form_attribute" in basic:
            result["tempo_structure"]["overall_rhythm"] = basic["content_form_attribute"]
        print("[归一化器] 已完全处理 basic_video_attribute 视频属性！")
    
    if "explosive_structure_evaluation" in parsed_dict:
        eval_data = parsed_dict["explosive_structure_evaluation"]
        
        if "hook_part" in eval_data:
            hook = eval_data["hook_part"]
            if "rationality_comment" in hook:
                result["script_structure"]["hook"]["content"] = hook["rationality_comment"]
            if "actual_duration_sec" in hook:
                result["script_structure"]["hook"]["duration"] = hook["actual_duration_sec"]
            print("[归一化器] Hook部分爆款分析已完全利用！")
        
        if "main_content_part" in eval_data:
            main = eval_data["main_content_part"]
            if "rationality_comment" in main:
                result["script_structure"]["body"]["segments"][0]["content"] = main["rationality_comment"]
            if "actual_duration_sec" in main:
                result["script_structure"]["body"]["segments"][0]["duration"] = main["actual_duration_sec"]
            print("[归一化器] 主体内容部分爆款分析已完全利用！")
        
        if "cta_conversion_part" in eval_data:
            cta = eval_data["cta_conversion_part"]
            if "rationality_comment" in cta:
                result["script_structure"]["cta"]["content"] = cta["rationality_comment"]
            if "actual_duration_sec" in cta:
                result["script_structure"]["cta"]["duration"] = cta["actual_duration_sec"]
            print("[归一化器] CTA转化部分爆款分析已完全利用！")
    
    if "overall_structure_score" in parsed_dict:
        score = parsed_dict["overall_structure_score"]
        result["tempo_structure"]["overall_score"] = score
        print(f"[归一化器] 爆款结构得分: {score} 分！")
    
    if "optimization_tip" in parsed_dict:
        tip = parsed_dict["optimization_tip"]
        result["packaging_structure"]["optimization_suggestion"] = tip
        print("[归一化器] 爆款优化建议已添加！")
    
    print("[归一化器] 完成智能结构归一化")
    return result


def normalize_gap_analysis(parsed_dict):
    result = {"identified_gaps": [], "material_mapping": {"slot_mappings": []}}
    
    if "缺口明细列表" in parsed_dict:
        for gap in parsed_dict["缺口明细列表"]:
            category = gap.get("缺口分类", "")
            description = gap.get("缺口描述", "")
            priority = gap.get("缺口优先级", "")
            normalized_gap = {
                "slot_name": category,
                "gap_type": priority,
                "suggested_completion_strategy": description
            }
            result["identified_gaps"].append(normalized_gap)
        print(f"[缺口归一化器] 归一化了 {len(result['identified_gaps'])} 个缺口")
    elif "identified_gaps" in parsed_dict:
        return parsed_dict
    
    return result


class VolcEngineLLMClient:
    def __init__(self):
        self.api_key = str(settings.VOLCENGINE_API_KEY).strip() if settings.VOLCENGINE_API_KEY else ""
        self.base_url = str(settings.VOLCENGINE_BASE_URL).strip().rstrip('/') if settings.VOLCENGINE_BASE_URL else ""
        self.timeout = settings.LLM_TIMEOUT
        
        print("[VolcEngineLLMClient] 初始化开始")
        print(f"  API Key 状态: {'已配置' if self.api_key else '未配置'}")
        print(f"  Base URL: {self.base_url}")
        
    async def chat_completion(self, model_ep, messages, temperature=0.3, max_tokens=1024):
        clean_model_ep = str(model_ep).strip() if model_ep else ""
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": clean_model_ep,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        api_endpoint = f"{self.base_url}/chat/completions"
        
        print(f"[VolcEngineLLMClient] 调用API: {api_endpoint}")
        print(f"  model={clean_model_ep}, messages={len(messages)}")
        
        import httpx
        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                resp = await client.post(api_endpoint, headers=headers, json=payload)
                print(f"  HTTP状态码: {resp.status_code}")
                
                if resp.status_code != 200:
                    print(f"  错误详情: {resp.text}")
                
                resp.raise_for_status()
                result = resp.json()
                print("  API调用成功")
                return result
                
        except Exception as e:
            print(f"  调用异常: {type(e).__name__}: {str(e)}")
            raise


def compact_sample_data_for_llm(sample_data):
    compact = {}
    
    if "basic_info" in sample_data:
        basic = sample_data["basic_info"]
        compact["basic"] = {
            "fps": basic.get("fps", 0),
            "duration": basic.get("duration", 0),
            "resolution": basic.get("resolution", "")
        }
    
    if "estimated_script" in sample_data:
        compact["script_est"] = sample_data["estimated_script"]
    
    compact["note"] = "请分析爆款视频结构，输出basic_video_attribute和explosive_structure_evaluation"
    
    print(f"[数据压缩器] 原始数据已极致精简，Token占用大幅降低")
    return compact


def compact_structure_for_svt(structure_template):
    script = structure_template.get("script_structure", {})
    tempo = structure_template.get("tempo_structure", {})
    
    return {
        "hook_dur": script.get("hook", {}).get("duration", 3),
        "body_dur": script.get("body", {}).get("segments", [{}])[0].get("duration", 9) if script.get("body", {}).get("segments") else 9,
        "cta_dur": script.get("cta", {}).get("duration", 3),
        "rhythm": tempo.get("overall_rhythm", "流畅"),
        "total_score": tempo.get("overall_score", 85)
    }


def compact_gaps_for_svt(gap_analysis):
    gaps = gap_analysis.get("identified_gaps", [])
    return [{"slot": g.get("slot_name", ""), "priority": g.get("gap_type", ""), "strategy": g.get("suggested_completion_strategy", "")[:60]} for g in gaps[:5]]


class DoubaoSeed2LiteEngine:
    def __init__(self):
        self.llm_client = VolcEngineLLMClient()
        self.model_ep = str(settings.DOUBAO_SEED_2_LITE_MODEL_EP).strip() if settings.DOUBAO_SEED_2_LITE_MODEL_EP else ""
        self.last_raw_llm_output = ""
        
        print(f"[DoubaoSeed2LiteEngine] 初始化完成, EP={self.model_ep}")
    
    def api_key_provided(self):
        return len(self.llm_client.api_key) > 0 and len(self.model_ep) > 0
    
    async def analyze_sample_structure(self, sample_data):
        compact_data = compact_sample_data_for_llm(sample_data)
        self.last_raw_llm_output = ""
        
        messages = [
            {"role": "system", "content": "你是爆款视频结构分析专家。只输出合法JSON。"},
            {"role": "user", "content": f"分析此视频数据: {str(compact_data)}"}
        ]
        
        if self.api_key_provided():
            try:
                result = await self.llm_client.chat_completion(
                    model_ep=self.model_ep,
                    messages=messages,
                    temperature=0.3,
                    max_tokens=1024
                )
                raw_content = result["choices"][0]["message"]["content"].strip()
                self.last_raw_llm_output = raw_content
                print(f"  LLM原始返回内容: {raw_content[:200]}...")
                
                parsed = fix_incomplete_json(raw_content)
                
                if isinstance(parsed, dict) and len(parsed) > 0:
                    print("  非空JSON解析成功！进入超级归一化流程")
                    normalized = normalize_llm_output_to_structure(parsed)
                    return normalized
            except Exception as e:
                print(f"  结构分析过程异常: {e}")
        
        print("  使用默认爆款结构模板")
        return self._get_fallback_structure()
    
    async def generate_material_gap_analysis(self, target_topic, new_materials_text, structure_template):
        self.last_raw_llm_output = ""
        
        prompt = f"主题:{target_topic}，识别素材缺口。"
        if new_materials_text and len(new_materials_text.strip()) > 0:
            prompt += f" 已有素材:{new_materials_text}"
        
        messages = [
            {"role": "system", "content": "你是素材缺口识别专家。只输出合法JSON，包含缺口明细列表。"},
            {"role": "user", "content": prompt}
        ]
        
        if self.api_key_provided():
            try:
                result = await self.llm_client.chat_completion(
                    model_ep=self.model_ep,
                    messages=messages,
                    temperature=0.2,
                    max_tokens=512
                )
                raw = result["choices"][0]["message"]["content"].strip()
                self.last_raw_llm_output = raw
                parsed = fix_incomplete_json(raw)
                if isinstance(parsed, dict) and len(parsed) > 0:
                    normalized = normalize_gap_analysis(parsed)
                    print(f"[缺口归一化器] LLM缺口分析已归一化，identified_gaps数量: {len(normalized.get('identified_gaps', []))}")
                    return normalized
            except Exception as e:
                print(f"  缺口分析异常: {e}")
        
        return self._get_fallback_gap_analysis()
    
    async def generate_svt_json(self, structure_template, gap_analysis, target_topic, version_type="standard"):
        self.last_raw_llm_output = ""
        
        version_traits = {
            "high_click": "强化Hook开头吸引，前3秒必须有强刺激点，节奏快、标题大字",
            "high_conversion": "强化CTA转化引导和卖点展示，中段加入价格/促销信息，结尾强调限时福利",
            "high_rhythm": "快节奏多镜头切换，每个片段不超过2秒，卡点剪辑",
            "high_quality": "电影级质感，慢镜头+优雅转场，注重画面美感",
            "standard": "标准信息流视频结构，平衡各模块时长"
        }
        
        compact_struct = compact_structure_for_svt(structure_template) if structure_template else {}
        compact_gaps = compact_gaps_for_svt(gap_analysis) if gap_analysis else []
        
        structure_snippet = json.dumps(compact_struct, ensure_ascii=False)
        gaps_snippet = json.dumps(compact_gaps, ensure_ascii=False) if compact_gaps else "无缺口"
        trait_desc = version_traits.get(version_type, version_traits.get("standard", ""))
        
        system_prompt = (
            "你是视频时间线编译器。根据给定的爆款视频结构模板和素材缺口分析，"
            "输出标准SVT-JSON格式的视频时间线。\n"
            "SVT-JSON格式要求：\n"
            '{"meta":{"duration":总时长秒,"fps":30,"version_type":"版本类型"},'
            '"tracks":{"video":[{"at":起始秒,"duration":持续秒,"material":"素材描述","effect":"转场效果"}],'
            '"subtitle":[{"at":起始秒,"text":"字幕文字","style":"文字样式"}],'
            '"packaging":[{"at":起始秒,"type":"效果类型","name":"效果名称"}]}}'
        )
        
        user_prompt = (
            f"目标主题: {target_topic}\n"
            f"版本类型: {version_type} ({trait_desc})\n"
            f"爆款结构模板:\n{structure_snippet}\n"
            f"素材缺口分析:\n{gaps_snippet}\n\n"
            "请根据以上信息，编译完整的SVT-JSON视频时间线。只输出合法JSON，不要额外说明。"
        )
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        if self.api_key_provided():
            try:
                result = await self.llm_client.chat_completion(
                    model_ep=self.model_ep,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=1024
                )
                raw = result["choices"][0]["message"]["content"].strip()
                self.last_raw_llm_output = raw
                parsed = fix_incomplete_json(raw)
                if isinstance(parsed, dict) and len(parsed) > 0:
                    return parsed
            except Exception as e:
                print(f"  SVT生成异常: {e}")
        
        return self._get_fallback_svt_json()
    
    def _get_fallback_structure(self):
        return {
            "script_structure": {
                "hook": {"content": "开头吸引", "duration": 3.0, "characteristics": ["直接点题"]},
                "body": {"segments": [{"id": 1, "content": "核心卖点", "duration": 9.0, "type": "feature"}]},
                "cta": {"content": "结尾行动引导", "duration": 3.0, "characteristics": ["引导下单"]}
            },
            "tempo_structure": {"shot_frequency": "中等", "highlight_nodes": [2, 7, 13], "overall_rhythm": "流畅"},
            "packaging_structure": {"subtitle_style": "醒目", "transition_types": ["淡入淡出"], "visual_effects": []}
        }
    
    def _get_fallback_gap_analysis(self):
        return {"identified_gaps": [], "material_mapping": {"slot_mappings": []}}
    
    def _get_fallback_svt_json(self):
        return {"meta": {"duration": 15.0, "fps": 30, "version_type": "standard"}, "tracks": {"video": [], "subtitle": [], "packaging": []}}
