"use client";

import { useEffect, useState } from "react";

import { api } from "../../lib/api";
import { exampleCategories } from "../../lib/constants";
import { FewShotExample } from "../../lib/types";
import { Button } from "../ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "../ui/card";
import { Input } from "../ui/input";
import { Textarea } from "../ui/textarea";

const emptyExample = {
  category: "Luxury bookings",
  user_message: "",
  assistant_message: "",
  notes: ""
};

export function ExamplesManager() {
  const [examples, setExamples] = useState<FewShotExample[]>([]);
  const [form, setForm] = useState(emptyExample);

  const loadExamples = async () => {
    const data = await api.listExamples();
    setExamples(data);
  };

  useEffect(() => {
    loadExamples().catch(() => undefined);
  }, []);

  const handleSubmit = async () => {
    const created = await api.createExample(form);
    setExamples((prev) => [created, ...prev]);
    setForm(emptyExample);
  };

  const handleDelete = async (id: number) => {
    await api.deleteExample(id);
    setExamples((prev) => prev.filter((example) => example.id !== id));
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Few-Shot Example Manager</CardTitle>
        <p className="text-sm text-slate">Curate examples to reinforce prompt behavior.</p>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label className="text-xs uppercase text-slate">Category</label>
            <select
              className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-pearl"
              value={form.category}
              onChange={(event) => setForm((prev) => ({ ...prev, category: event.target.value }))}
            >
              {exampleCategories.map((category) => (
                <option key={category} value={category} className="text-ink">
                  {category}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="text-xs uppercase text-slate">Notes</label>
            <Input
              value={form.notes}
              onChange={(event) => setForm((prev) => ({ ...prev, notes: event.target.value }))}
              placeholder="Optional guidance"
            />
          </div>
        </div>
        <div>
          <label className="text-xs uppercase text-slate">User Message</label>
          <Textarea
            value={form.user_message}
            onChange={(event) => setForm((prev) => ({ ...prev, user_message: event.target.value }))}
          />
        </div>
        <div>
          <label className="text-xs uppercase text-slate">Assistant Response</label>
          <Textarea
            value={form.assistant_message}
            onChange={(event) => setForm((prev) => ({ ...prev, assistant_message: event.target.value }))}
          />
        </div>
        <Button onClick={handleSubmit}>Add Example</Button>

        <div className="space-y-4">
          {examples.map((example) => (
            <div key={example.id} className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <div className="flex items-center justify-between">
                <div>
                  <div className="text-sm font-semibold text-pearl">{example.category}</div>
                  <div className="text-xs text-slate">{example.notes}</div>
                </div>
                <Button variant="ghost" onClick={() => handleDelete(example.id)}>
                  Remove
                </Button>
              </div>
              <div className="mt-3 grid gap-3 text-xs text-slate">
                <div>
                  <span className="uppercase">User:</span> {example.user_message}
                </div>
                <div>
                  <span className="uppercase">Assistant:</span> {example.assistant_message}
                </div>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
