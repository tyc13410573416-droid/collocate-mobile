/* Real backend recordings replayed verbatim in demo mode (阶段二联调数据, 2026-11-26).
   The browser shows exactly what the rule engine returned: it never recomputes the gate,
   never promotes review/abstain to pass, and never rewrites the recorded readings. */
window.MEDTRACE_REAL_CASES = {
  CR100: {
    label: "肌酐 100 · 新旧标准冲突",
    gender: "男",
    text: "患者男，45岁。血肌酐 100.0 μmol/L（参考范围 57—97）。",
    source: "阶段二联调数据 / cr100_conflict.json / 2026-11-26",
    payload: {
      "request_id": "mock-25c2e6f237",
      "report_id": "TANG-CR100",
      "mcp_tools": {
        "available": true,
        "parse_report": {
          "matched_count": 1,
          "items": [
            {
              "indicator": "Cr",
              "name": "血肌酐",
              "value": 100,
              "unit": "μmol/L",
              "confidence": 0.9
            }
          ],
          "raw_text": "合成数据：患者45岁，男性。血肌酐（Cr）为 100 μmol/L，参考范围是 57-97 μmol/L。",
          "patient_info": {
            "age": 45,
            "gender": "男"
          },
          "metadata": {
            "extraction_confidence": 0.95
          }
        },
        "references": [
          {
            "found": true,
            "key": "cr",
            "name": "血肌酐",
            "name_en": "Cr",
            "unit": "μmol/L",
            "reference_range": "男 57–97；女 41–73（20–59岁）",
            "abnormal_direction": "偏高",
            "clinical_significance": "偏高：可能提示肾功能不全或肾小球滤过率下降",
            "source": "WS/T 404.5-2012",
            "alias": [
              "肌酐"
            ],
            "source_id": "WS/T 404.5-2012",
            "source_version": "v1",
            "effective_date": "2012",
            "versions": [
              {
                "name": "血肌酐",
                "name_en": "Cr",
                "unit": "μmol/L",
                "source_id": "WS/T 404.5-2023修订",
                "source_version": "v2",
                "effective_date": "2023",
                "reference_range": "男 59–104；女 45–84",
                "note": "模拟版本变更（酶法参考区间），仅用于演示，不代表真实标准修订",
                "gender_range": {
                  "male": {
                    "low": 59,
                    "high": 104
                  },
                  "female": {
                    "low": 45,
                    "high": 84
                  }
                }
              }
            ],
            "gender_range": {
              "male": {
                "low": 57,
                "high": 97
              },
              "female": {
                "low": 41,
                "high": 73
              }
            },
            "reference_count": 2
          }
        ],
        "evidence_gates": [
          {
            "indicator": "Cr",
            "name": "血肌酐",
            "result": {
              "decision_gate": "review",
              "confidence": 0.95,
              "evidence_status": "conflict",
              "conflicts": [
                {
                  "field": "reference_range",
                  "dimension": "male",
                  "source_a": "WS/T 404.5-2012",
                  "source_b": "WS/T 404.5-2023修订",
                  "position_a": "above",
                  "position_b": "within",
                  "detail": "WS/T 404.5-2012 男 57–97 （判定 above）vs WS/T 404.5-2023修订 男 59–104（判定 within）"
                }
              ],
              "next_action": "来源参考区间不一致，需人工复核后再给结论",
              "source_versions": [
                {
                  "source_id": "WS/T 404.5-2012",
                  "version": "v1",
                  "effective_date": "2012"
                },
                {
                  "source_id": "WS/T 404.5-2023修订",
                  "version": "v2",
                  "effective_date": "2023"
                }
              ]
            }
          }
        ]
      },
      "status": "success",
      "patient_info": {
        "age": 45,
        "gender": "男"
      },
      "lab_results": [
        {
          "test_name": "血肌酐",
          "abbreviation": "CR",
          "value": 100,
          "unit": "μmol/L",
          "reference_range": "57-97",
          "status": "high",
          "report_reference_range": "57-97"
        }
      ],
      "medications": [],
      "metadata": {
        "extraction_confidence": 0.95
      },
      "decision_gate": "review",
      "confidence": 0.95,
      "evidence_status": "conflict",
      "conflicts": [
        {
          "field": "reference_range",
          "dimension": "male",
          "source_a": "WS/T 404.5-2012",
          "source_b": "WS/T 404.5-2023修订",
          "position_a": "above",
          "position_b": "within",
          "detail": "WS/T 404.5-2012 男 57–97 （判定 above）vs WS/T 404.5-2023修订 男 59–104（判定 within）"
        }
      ],
      "next_action": "人工确认参考范围版本后再继续核查",
      "clarification": null,
      "source_versions": [
        "WS/T 404.5-2012",
        "WS/T 404.5-2023修订"
      ],
      "answer": "当前处于安全复核状态，暂不能给出确定的偏高、偏低或正常结论。复核原因：人工确认参考范围版本后再继续核查。请核对原始报告、患者信息和来源版本后再继续。",
      "items": [
        {
          "indicator_code": "CR",
          "indicator_name": "血肌酐",
          "value": 100,
          "unit": "μmol/L",
          "status": "high",
          "source_id": "SRC-TANG-CR100-CR",
          "reference_range": {
            "low": 57,
            "high": 97
          },
          "sources": [
            "SRC-TANG-CR100-CR"
          ]
        }
      ],
      "citations": [
        {
          "id": "来源1",
          "source_id": "SRC-TANG-CR100-CR",
          "title": "合成检验单 TANG-CR100",
          "excerpt": "CR 100.0 μmol/L；参考范围 57—97",
          "url": "#source-SRC-TANG-CR100-CR"
        }
      ],
      "reasoning": [
        {
          "step": "01",
          "title": "指标抽取",
          "detail": "识别并统一 1 项指标的名称、数值和单位。"
        },
        {
          "step": "02",
          "title": "参考范围核对",
          "detail": "逐项核对参考范围，标记 1 项异常方向。"
        },
        {
          "step": "03",
          "title": "来源汇总",
          "detail": "保留 source_id 和引用卡片，结果交由专业人员复核。"
        },
        {
          "step": "04",
          "title": "证据门控",
          "detail": "人工确认参考范围版本后再继续核查；证据状态：conflict。"
        }
      ],
      "warnings": [],
      "interaction": {
        "status": "pass",
        "warnings": [],
        "checked_medications": [],
        "checked_indicators": []
      },
      "normalization": [
        {
          "status": "pass",
          "indicator": "CR",
          "value": 100,
          "unit": "μmol/L",
          "original_value": 100,
          "original_unit": "μmol/L",
          "conversion": "identity",
          "confidence": 1
        }
      ],
      "retrieval": {
        "vector_hits": 10,
        "keyword_hits": 5,
        "reranked": 3,
        "sources": [
          {
            "title": "WS/T 405 参考区间（演示）",
            "score": 0.92
          },
          {
            "title": "合成检验单与字段说明（演示）",
            "score": 0.88
          },
          {
            "title": "药品说明书核查入口（演示）",
            "score": 0.84
          }
        ]
      },
      "knowledge_evidence": {
        "raw_json": "{\"entity\":\"ALT\",\"value\":68,\"unit\":\"U/L\",\"needs_review\":true}",
        "checked_fields": [
          "实体名称",
          "数值与单位",
          "参考范围",
          "来源编号"
        ],
        "review_note": "大模型抽取后由人工确认字段，再进入知识库。"
      },
      "graph": {
        "nodes": [
          {
            "id": "indicator",
            "label": "CR",
            "kind": "指标"
          },
          {
            "id": "reference",
            "label": "参考范围",
            "kind": "标准"
          }
        ],
        "edges": [
          {
            "source": "indicator",
            "target": "reference",
            "label": "核对"
          }
        ]
      },
      "trace": [
        "parse_report",
        "normalize",
        "query_reference",
        "evidence_gate",
        "summarize"
      ],
      "trace_log": [
        {
          "tool": "parse_report",
          "status": "done",
          "elapsed_ms": 120
        },
        {
          "tool": "normalize",
          "status": "done",
          "elapsed_ms": 90
        },
        {
          "tool": "query_reference",
          "status": "done",
          "elapsed_ms": 340
        },
        {
          "tool": "evidence_gate",
          "status": "review",
          "elapsed_ms": 80
        },
        {
          "tool": "summarize",
          "status": "done",
          "elapsed_ms": 190
        }
      ],
      "meta": {
        "llm_model": "glm-4.7",
        "embedding_model": "embedding-3",
        "rag_config_count": 34
      },
      "disclaimer": "本结果仅供辅助参考，不构成任何临床诊断或用药建议。医学决策请务必以执业医师意见为准。",
      "frontend_note": "合成数据；门控由确定性规则引擎生成，前端只渲染，不改写结论。"
    },
  },
  AFP: {
    label: "甲胎蛋白 · 知识库未收录",
    gender: "未知",
    text: "患者信息未提供。甲胎蛋白（AFP）8.0 ng/mL（参考范围 0—7）。",
    source: "阶段二联调数据 / unknown_abstain.json / 2026-11-26",
    payload: {
      "request_id": "mock-d04dec7fdb",
      "report_id": "TANG-UNKNOWN",
      "mcp_tools": {
        "available": true,
        "parse_report": {
          "matched_count": 0,
          "items": [],
          "raw_text": "合成数据：甲胎蛋白（AFP）为 8 ng/mL，参考范围是 0-7 ng/mL。",
          "patient_info": {
            "age": null,
            "gender": "未知"
          },
          "metadata": {
            "extraction_confidence": 0
          }
        },
        "references": [],
        "evidence_gates": []
      },
      "status": "success",
      "patient_info": {
        "age": null,
        "gender": "未知"
      },
      "lab_results": [
        {
          "test_name": "甲胎蛋白",
          "abbreviation": "AFP",
          "value": 8,
          "unit": "ng/mL",
          "reference_range": "0-7",
          "status": "high"
        }
      ],
      "medications": [],
      "metadata": {
        "extraction_confidence": 0.95
      },
      "decision_gate": "abstain",
      "confidence": 0.95,
      "evidence_status": "missing",
      "conflicts": [],
      "next_action": "知识库未收录该指标，建议咨询专业人员",
      "clarification": null,
      "source_versions": [
        "WS/T 405-v1（演示）"
      ],
      "answer": "当前输入缺少可用的检验依据，暂不输出确定性解读。建议补充原始报告并咨询专业人员。",
      "items": [
        {
          "indicator_code": "AFP",
          "indicator_name": "甲胎蛋白",
          "value": 8,
          "unit": "ng/mL",
          "status": "high",
          "source_id": "SRC-TANG-UNKNOWN-AFP",
          "reference_range": {
            "low": 0,
            "high": 7
          },
          "sources": [
            "SRC-TANG-UNKNOWN-AFP"
          ]
        }
      ],
      "citations": [
        {
          "id": "来源1",
          "source_id": "SRC-TANG-UNKNOWN-AFP",
          "title": "合成检验单 TANG-UNKNOWN",
          "excerpt": "AFP 8.0 ng/mL；参考范围 0—7",
          "url": "#source-SRC-TANG-UNKNOWN-AFP"
        }
      ],
      "reasoning": [
        {
          "step": "01",
          "title": "指标抽取",
          "detail": "识别并统一 1 项指标的名称、数值和单位。"
        },
        {
          "step": "02",
          "title": "参考范围核对",
          "detail": "逐项核对参考范围，标记 1 项异常方向。"
        },
        {
          "step": "03",
          "title": "来源汇总",
          "detail": "保留 source_id 和引用卡片，结果交由专业人员复核。"
        },
        {
          "step": "04",
          "title": "证据门控",
          "detail": "知识库未收录该指标，建议咨询专业人员；证据状态：missing。"
        }
      ],
      "warnings": [],
      "interaction": {
        "status": "pass",
        "warnings": [],
        "checked_medications": [],
        "checked_indicators": []
      },
      "normalization": [
        {
          "status": "review",
          "indicator": "AFP",
          "input": {
            "value": 8,
            "unit": "ng/mL"
          },
          "message": "缺少输入或目标单位"
        }
      ],
      "retrieval": {
        "vector_hits": 10,
        "keyword_hits": 5,
        "reranked": 3,
        "sources": [
          {
            "title": "WS/T 405 参考区间（演示）",
            "score": 0.92
          },
          {
            "title": "合成检验单与字段说明（演示）",
            "score": 0.88
          },
          {
            "title": "药品说明书核查入口（演示）",
            "score": 0.84
          }
        ]
      },
      "knowledge_evidence": {
        "raw_json": "{\"entity\":\"ALT\",\"value\":68,\"unit\":\"U/L\",\"needs_review\":true}",
        "checked_fields": [
          "实体名称",
          "数值与单位",
          "参考范围",
          "来源编号"
        ],
        "review_note": "大模型抽取后由人工确认字段，再进入知识库。"
      },
      "graph": {
        "nodes": [
          {
            "id": "indicator",
            "label": "AFP",
            "kind": "指标"
          },
          {
            "id": "reference",
            "label": "参考范围",
            "kind": "标准"
          }
        ],
        "edges": [
          {
            "source": "indicator",
            "target": "reference",
            "label": "核对"
          }
        ]
      },
      "trace": [
        "parse_report",
        "normalize",
        "query_reference",
        "evidence_gate",
        "summarize"
      ],
      "trace_log": [
        {
          "tool": "parse_report",
          "status": "done",
          "elapsed_ms": 120
        },
        {
          "tool": "normalize",
          "status": "done",
          "elapsed_ms": 90
        },
        {
          "tool": "query_reference",
          "status": "done",
          "elapsed_ms": 340
        },
        {
          "tool": "evidence_gate",
          "status": "abstain",
          "elapsed_ms": 80
        },
        {
          "tool": "summarize",
          "status": "done",
          "elapsed_ms": 190
        }
      ],
      "meta": {
        "llm_model": "glm-4.7",
        "embedding_model": "embedding-3",
        "rag_config_count": 34
      },
      "disclaimer": "本结果仅供辅助参考，不构成任何临床诊断或用药建议。医学决策请务必以执业医师意见为准。",
      "frontend_note": "合成数据；门控由确定性规则引擎生成，前端只渲染，不改写结论。"
    },
  },
};
