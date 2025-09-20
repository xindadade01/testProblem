import pytest
import os
from build_model import build_summarizer, build_analyzer,generate_prompt


def test_build_summarizer_success():
    """测试摘要模型成功加载"""
    # 执行测试
    model = build_summarizer("csebuetnlp/mT5-small")

    # 验证结果
    assert model is not None, "模型加载失败"
    assert hasattr(model, "__call__"), "模型不可调用"
    assert model.task == "summarization", "模型任务类型错误"


def test_build_analyzer_success():
    """测试分类模型成功加载"""
    model = build_analyzer("uer/roberta-base-finetuned-dianping-chinese")

    assert model is not None
    assert hasattr(model, "__call__"), "模型不可调用"
    assert model.task == "text-generation"

def test_generate_promot_success():
    textNone = None
    promtNone = generate_prompt(textNone)
    assert promtNone is None

    textNotNone = "今天天气真好"
    promtNotNone = generate_prompt(textNotNone)
    assert promtNotNone is not  None
