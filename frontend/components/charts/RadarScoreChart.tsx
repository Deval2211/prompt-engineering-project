"use client";

import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer
} from "recharts";

import { EvaluationScore } from "../../lib/types";

export function RadarScoreChart({ score }: { score: EvaluationScore }) {
  const data = [
    { label: "Persona", value: score.persona_consistency },
    { label: "Tone", value: score.tone_consistency },
    { label: "Rules", value: score.business_rule_compliance },
    { label: "Security", value: score.prompt_security },
    { label: "Helpfulness", value: score.helpfulness }
  ];

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer>
        <RadarChart data={data}>
          <PolarGrid stroke="rgba(255,255,255,0.12)" />
          <PolarAngleAxis dataKey="label" tick={{ fill: "#f3e4b3", fontSize: 12 }} />
          <Radar dataKey="value" stroke="#d7b36a" fill="#d7b36a" fillOpacity={0.35} />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
