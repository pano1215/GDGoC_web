import "jsr:@supabase/functions-js/edge-runtime.d.ts";

import {
  OPENSEARCH_ID,
  OPENSEARCH_PW,
  OPENSEARCH_URL,
} from "../_shared/constants.ts";
import { JSON_HEADERS } from "../_shared/constants.ts";

async function fetch_news_trends(req: Request): Promise<Response> {
  const url = new URL(req.url);
  const keywords = url.searchParams.get("keywords");

  // 🔧 수정 1: aggregation 안에서 기사도 가져오도록 top_hits 추가
  const payload: any = {
    query: {
      match_all: {},
    },
    size: 0, // 트렌드 중심 API라서 문서 전체는 안 가져옴
    aggs: {
      group_by_date: {
        date_histogram: {
          field: "created_at",
          calendar_interval: "day", // 🔧 수정 2: interval → calendar_interval
        },
        aggs: {
          articles: {
            top_hits: {
              _source: ["title", "body", "created_at"], // 🔧 수정 3: 필요한 필드만 가져오기
              size: 3, // 날짜별 기사 3개
            },
          },
        },
      },
    },
  };

  // 🔧 수정 4: 키워드 검색 처리
  if (keywords) {
    payload.query = {
      match: { title: keywords },
    };
  }

  const data = JSON.stringify(payload);

  const endpoint = `${OPENSEARCH_URL}/news/_search`;
  const auth = "Basic " + btoa(`${OPENSEARCH_ID}:${OPENSEARCH_PW}`);

  const resp = await fetch(endpoint, {
    method: "POST",
    headers: {
      Authorization: auth,
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: data,
  });

  const respText = await resp.text();
  const respJson = JSON.parse(respText);

  // 🔧 수정 5: aggregation 안전 처리 (에러 방지)
  const buckets =
    respJson?.aggregations?.group_by_date?.buckets ?? [];

  // 🔧 수정 6: 기사 데이터까지 반환하도록 구조 변경
  const trends = buckets.map((bucket: any) => ({
    date: bucket.key_as_string,
    count: bucket.doc_count,
    articles: bucket.articles.hits.hits.map((hit: any) => ({
      title: hit._source.title,
      body: hit._source.body,
      created_at: hit._source.created_at,
    })),
  }));

  return new Response(JSON.stringify(trends), {
    status: resp.status,
    headers: JSON_HEADERS,
  });
}

Deno.serve(fetch_news_trends);