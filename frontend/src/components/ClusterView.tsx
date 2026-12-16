import type { StoryGroup } from "../api/types";
import { LanguageBadge } from "./LanguageBadge";

interface Props {
  stories: StoryGroup[];
}

export function ClusterView({ stories }: Props) {
  if (!stories.length) {
    return (
      <div className="card">
        <p className="muted" style={{ margin: 0 }}>
          No live stories yet. Add a message above to start grouping claims across languages.
        </p>
      </div>
    );
  }

  return (
    <div>
      {stories.map((story) => (
        <div key={story.cluster_id} className="card">
          <div className="row between" style={{ marginBottom: 10 }}>
            <strong>Story #{story.cluster_id}</strong>
            <span className="status-pill ok">
              Appears in {story.language_count} language{story.language_count === 1 ? "" : "s"} ({story.item_count} item{story.item_count === 1 ? "" : "s"})
            </span>
          </div>
          {story.items.map((item) => (
            <div
              key={item.id}
              style={{
                padding: "8px 0",
                borderTop: "1px solid var(--border)",
              }}
            >
              <div className="row" style={{ marginBottom: 4 }}>
                <LanguageBadge langCode={item.lang} script={item.script} />
                <span className="small muted">{item.ts}</span>
              </div>
              <div dir="auto">{item.text}</div>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
