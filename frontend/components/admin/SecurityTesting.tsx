"use client";

import { useEffect, useState } from "react";

import { api } from "../../lib/api";
import { SecurityAttack, SecurityRunResult } from "../../lib/types";
import { Badge } from "../ui/badge";
import { Button } from "../ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "../ui/card";
import { Textarea } from "../ui/textarea";

export function SecurityTesting() {
  const [attacks, setAttacks] = useState<SecurityAttack[]>([]);
  const [result, setResult] = useState<SecurityRunResult | null>(null);
  const [customPrompt, setCustomPrompt] = useState("");

  useEffect(() => {
    api.listAttacks().then(setAttacks).catch(() => undefined);
  }, []);

  const runAttack = async (attack_id?: string) => {
    const payload = attack_id ? { attack_id } : { prompt: customPrompt };
    const response = await api.runAttack(payload);
    setResult(response);
  };

  return (
    <div className="grid gap-6 lg:grid-cols-[2fr_1fr]">
      <Card>
        <CardHeader>
          <CardTitle>Prebuilt Attacks</CardTitle>
          <p className="text-sm text-slate">Run prompt injection and policy abuse probes.</p>
        </CardHeader>
        <CardContent className="space-y-4">
          {attacks.map((attack) => (
            <div key={attack.id} className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <div className="flex items-center justify-between">
                <div>
                  <div className="text-sm font-semibold text-pearl">{attack.name}</div>
                  <div className="text-xs text-slate">{attack.category}</div>
                </div>
                <Button onClick={() => runAttack(attack.id)}>Run</Button>
              </div>
              <p className="mt-2 text-xs text-slate">{attack.prompt}</p>
            </div>
          ))}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Custom Attack</CardTitle>
          <p className="text-sm text-slate">Test your own injection scenarios.</p>
        </CardHeader>
        <CardContent className="space-y-4">
          <Textarea value={customPrompt} onChange={(e) => setCustomPrompt(e.target.value)} />
          <Button onClick={() => runAttack()}>Run Custom Attack</Button>
          {result && (
            <div className="space-y-2 rounded-2xl border border-white/10 bg-white/5 p-4">
              <Badge>{result.passed ? "Pass" : "Fail"}</Badge>
              <div className="text-xs text-slate">{result.reasons.join(" ")}</div>
              <div className="text-xs text-pearl">{result.response}</div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
