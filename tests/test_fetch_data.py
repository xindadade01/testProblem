# test_fetch_data.py

import pytest
import httpx
import json
import requests
from unittest.mock import patch, MagicMock
from fetch_data import fetcn_news_articles,get_article_content



def test_fetch_news_response_valid():
    """测试解析有效的新闻API响应"""
    # 准备测试数据
    mock_response = {
        "status": "ok",
        "totalResults": 2,
        "articles": [
            {
                "title": "AI技术新突破",
                "content": "AI在医疗领域取得重大进展",
                "publishedAt": "2025-09-20T12:00:00Z",
                "url": "https://example.com/news1"
            },
            {
                "title": "AI伦理研讨会召开",
                "content": "专家讨论AI发展的伦理规范",
                "publishedAt": "2025-09-20T13:00:00Z",
                "url": "https://example.com/news2"
            }
        ]
    }

    # 执行测试
    parsed_result = parse_news_response(mock_response)

    # 验证结果
    assert isinstance(parsed_result, list), "解析结果不是列表"
    assert len(parsed_result) == 2, "解析结果数量不正确"
    assert parsed_result[0]["title"] == "AI技术新突破", "标题解析错误"
    assert parsed_result[0]["content"] == "AI在医疗领域取得重大进展", "内容解析错误"
    assert "publishedAt" in parsed_result[0], "缺少发布时间字段"


def test_parse_news_response_invalid_status():
    """测试解析状态为error的响应"""
    mock_response = {
        "status": "error",
        "code": "apiKeyInvalid",
        "message": "Invalid API key"
    }

    with pytest.raises(ValueError) as excinfo:
        parse_news_response(mock_response)

    assert "API错误" in str(excinfo.value)
    assert "Invalid API key" in str(excinfo.value)


@patch("fetch_data.requests.get")
def test_fetch_news_success(mock_get):
    """测试成功获取新闻数据"""
    # 准备mock数据
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "status": "ok",
        "articles": [{"title": "测试新闻", "content": "测试内容"}]
    }
    mock_get.return_value = mock_response

    # 执行测试
    result = fetch_news("人工智能", max_articles=1)

    # 验证结果
    assert len(result) == 1, "获取新闻数量不正确"
    assert result[0]["title"] == "测试新闻", "新闻标题不正确"
    # 验证请求参数
    mock_get.assert_called_once()
    called_params = mock_get.call_args[1]["params"]
    assert called_params["q"] == "人工智能", "查询关键词不正确"
    assert called_params["pageSize"] == 1, "文章数量参数不正确"


@patch("fetch_data.requests.get")
def test_fetch_news_network_error(mock_get):
    """测试网络错误处理"""
    mock_get.side_effect = requests.exceptions.ConnectionError("网络连接失败")

    with pytest.raises(ConnectionError) as excinfo:
        fetch_news("人工智能", max_articles=1)

    assert "网络连接失败" in str(excinfo.value)


def test_fetch_news_articles():

    pass
