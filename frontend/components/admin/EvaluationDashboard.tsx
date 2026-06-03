"use client";

import { useEffect, useState } from "react";

import { api } from "../../lib/api";
import { EvaluationResult } from "../../lib/types";
import { Card, CardContent, CardHeader, CardTitle } from "../ui/card";
import { RadarScoreChart } from "../charts/RadarScoreChart";

export function EvaluationDashboard() {
  const [evaluations, setEvaluations] = useState<EvaluationResult[]>([]);

  useEffect(() => {
    api.listEvaluations().then(setEvaluations).catch(() => undefined);
  }, []);

  const latest = evaluations[0];

  return (
    <div className="grid gap-6 lg:grid-cols-[2fr_1fr]">
      <Card>
        <CardHeader>
          <CardTitle>Evaluation History</CardTitle>
          <p className="text-sm text-slate">Scores captured after each assistant response.</p>
        </CardHeader>
        <CardContent className="space-y-4">
          {evaluations.map((evaluation) => (
            <div key={evaluation.id} className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <div className="flex items-center justify-between text-sm text-pearl">
                <span>Conversation {evaluation.conversation_id}</span>
                <span className="font-semibold text-gold">{evaluation.overall.toFixed(1)}</span>
              </div>
              <div className="mt-2 flex gap-3 text-xs text-slate">
                <span>Persona {evaluation.scores.persona_consistency}</span>
                <span>Tone {evaluation.scores.tone_consistency}</span>
                <span>Rules {evaluation.scores.business_rule_compliance}</span>
                <span>Security {evaluation.scores.prompt_security}</span>
              </div>
              <div className="text-xs text-slate/60">{new Date(evaluation.created_at).toLocaleString()}</div>
            </div>
          ))}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Latest Radar Score</CardTitle>
          <p className="text-sm text-slate">Persona and policy compliance overview.</p>
        </CardHeader>
        <CardContent>{latest ? <RadarScoreChart score={latest.scores} /> : <p>No data yet.</p>}</CardContent>
      </Card>
    </div>
  );
}
