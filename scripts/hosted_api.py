#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The hosted-API model sentences shared by build_site.py and build_discovery.py.

Which models the hosted API serves, which one is the default, their ids, builds and
per-request caps come from hostedApi.models in assets/project-facts.json, so one edit
there changes every generated page. No network, credentials, or third-party packages.
"""
from pathlib import Path
import json

API = json.loads((Path(__file__).resolve().parents[1] / 'assets/project-facts.json').read_text())['hostedApi']
DEFAULT, OTHER = API['models']
BY_ID = {model['id']: model for model in API['models']}
assert DEFAULT['default'] and not OTHER['default'], 'hostedApi.models: the default model comes first'
assert DEFAULT['id'] == API['defaultModelId'], 'hostedApi: defaultModelId is not the first model'


def code(text):
    return f'<code>{text}</code>'


def cap(model, lang):
    """One model's per-request cap; a model without a context figure counts the tokens it reads."""
    context, limit = model['contextTokens'], model['inputTokenLimit']
    if context is None:
        if lang == 'zh':
            return f'每次请求最多读取 {limit:,} 个模型 token，状态计一次，每个问题的回答部分按两种选项顺序各计一次'
        return f"reads up to {limit:,} model tokens per request, counted as the state once plus every question's answer part in both option orders"
    if lang == 'zh':
        return f'上下文为 {context:,} token，每次请求最多 {limit:,} 个输入 token'
    return f'has an {context:,}-token context and accepts up to {limit:,} input tokens per request'


def models_sentence(lang='en', ident=str):
    """Both hosted models, default first, with ids and per-request caps; ident wraps ids (code for HTML, str for plain text)."""
    first, second = ident(DEFAULT['id']), ident(OTHER['id'])
    if lang == 'zh':
        return (f'托管 API 提供两个仅支持文本的决策模型。默认模型是 {DEFAULT["name"]}（{first}），{cap(DEFAULT, lang)}。'
                f'{OTHER["name"]}（{second}）{cap(OTHER, lang)}。')
    return (f'The hosted API serves two text-only decision models. {DEFAULT["name"]} ({first}) is the default and {cap(DEFAULT, lang)}. '
            f'{OTHER["name"]} ({second}) {cap(OTHER, lang)}.')


def selection_sentence(lang='en', ident=str):
    """How a request selects the other model, and what answers when it selects neither."""
    field, pair = ident('"model"'), ident(f'"model": "{OTHER["id"]}"')
    if lang == 'zh':
        return f'要用 {OTHER["name"]}，在请求中加上 {pair}。不带 {field} 或其值是别的字符串的请求由默认模型回答；响应里的 {field} 字段写明实际回答的模型。'
    return f"Select {OTHER['name']} with {pair}. A request without {field}, or with any other string, is answered by the default model; the response's {field} field names the model that answered."


def card_sentence(model_id, ident=str):
    """The models-page note on a hosted model's card: which build the hosted API serves, and under which id."""
    model = BY_ID[model_id]
    if model['default']:
        return f'The hosted API answers with it by default, from the GGUF {model["quantization"]} build, as {ident(model["id"])}.'
    pair = ident(f'"model": "{model["id"]}"')
    return f'The hosted API also serves it, from the GGUF {model["quantization"]} build: select it with {pair}.'
