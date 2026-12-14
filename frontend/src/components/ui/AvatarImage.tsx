import { useState } from "react";

interface AvatarImageProps {
  url?: string | null;
  handle?: string | null;
  name?: string | null;
  className?: string;
  fallbackDicebear?: boolean;
}

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

function resolveInitialAvatar(
  url: string | null | undefined,
  handle: string | null | undefined,
  name: string | null | undefined,
  fallbackDicebear: boolean
): { src: string | null; stage: "url" | "github" | "dicebear" | "initial"; cleanHandle: string | null } {
  const rawHandle = handle ? handle.replace(/^@/, "").trim() : null;
  const cleanHandle = rawHandle && !UUID_RE.test(rawHandle) ? rawHandle : null;
  const isBlockedCdn = url?.includes("licdn.com");
  const validUrl = isBlockedCdn ? null : url || null;
  if (validUrl) return { src: validUrl, stage: "url", cleanHandle };
  if (cleanHandle) return { src: `https://github.com/${cleanHandle}.png`, stage: "github", cleanHandle };
  if (fallbackDicebear) {
    const seed = encodeURIComponent(name || rawHandle || "?");
    return {
      src: `https://api.dicebear.com/7.x/initials/svg?seed=${seed}&backgroundColor=0707f2&textColor=ffffff`,
      stage: "dicebear",
      cleanHandle,
    };
  }
  return { src: null, stage: "initial", cleanHandle };
}

export default function AvatarImage({
  url,
  handle,
  name,
  className = "w-full h-full object-cover",
  fallbackDicebear = true,
}: AvatarImageProps) {
  const propsKey = `${url ?? ""}|${handle ?? ""}|${name ?? ""}|${fallbackDicebear}`;
  const initial = resolveInitialAvatar(url, handle, name, fallbackDicebear);
  const [override, setOverride] = useState<{
    key: string;
    src: string | null;
    stage: "url" | "github" | "dicebear" | "initial";
  } | null>(null);

  const current = override && override.key === propsKey ? override : { key: propsKey, ...initial };
  const imgSrc = current.src;
  const stage = current.stage;

  const handleError = () => {
    const rawHandle = handle ? handle.replace(/^@/, "").trim() : null;
    const nextHandle = rawHandle && !UUID_RE.test(rawHandle) ? rawHandle : null;
    if (stage === "url" && nextHandle && imgSrc !== `https://github.com/${nextHandle}.png`) {
      setOverride({ key: propsKey, src: `https://github.com/${nextHandle}.png`, stage: "github" });
    } else if ((stage === "url" || stage === "github") && fallbackDicebear) {
      const seed = encodeURIComponent(name || nextHandle || "?");
      setOverride({
        key: propsKey,
        src: `https://api.dicebear.com/7.x/initials/svg?seed=${seed}&backgroundColor=0707f2&textColor=ffffff`,
        stage: "dicebear",
      });
    } else {
      setOverride({ key: propsKey, src: null, stage: "initial" });
    }
  };

  if (stage === "initial" || !imgSrc) {
    return <span>{name?.charAt(0).toUpperCase() || initial.cleanHandle?.charAt(0).toUpperCase() || "?"}</span>;
  }

  return (
    <img
      src={imgSrc}
      alt={name || handle || ""}
      referrerPolicy="no-referrer"
      className={className}
      onError={handleError}
    />
  );
}
