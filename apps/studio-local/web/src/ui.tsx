import { useState, type ReactNode } from "react";
import {
  ChevronDown,
  Check,
  LoaderCircle,
  FileVideo,
  Music,
  Image,
  Box,
  File,
} from "lucide-react";
import { type Asset, type Any, titleStatus } from "./types";
export function IconButton({
  title,
  children,
  onClick,
  disabled = false,
  active = false,
  className = "",
}: {
  title: string;
  children: ReactNode;
  onClick?: () => void;
  disabled?: boolean;
  active?: boolean;
  className?: string;
}) {
  return (
    <button
      type="button"
      title={title}
      aria-label={title}
      disabled={disabled}
      onClick={onClick}
      className={"icon-button " + (active ? "active " : "") + className}
    >
      {children}
    </button>
  );
}
export function Empty({
  icon,
  heading,
  children,
}: {
  icon?: ReactNode;
  heading: string;
  children?: ReactNode;
}) {
  return (
    <div className="empty">
      {icon}
      <h3>{heading}</h3>
      <div>{children}</div>
    </div>
  );
}
export function Pill({
  status,
  children,
}: {
  status?: string;
  children?: ReactNode;
}) {
  return (
    <span className={"pill " + (status || "")}>
      {children || titleStatus[status || ""] || status}
    </span>
  );
}
export function Fold({
  title,
  children,
  open = true,
  badge,
}: {
  title: string;
  children: ReactNode;
  open?: boolean;
  badge?: ReactNode;
}) {
  return (
    <details className="fold" open={open}>
      <summary>
        {title}
        {badge}
        <ChevronDown size={14} />
      </summary>
      <div className="fold-body">{children}</div>
    </details>
  );
}
export function Field({
  label,
  children,
  hint,
}: {
  label: string;
  children: ReactNode;
  hint?: string;
}) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
      {hint && <small>{hint}</small>}
    </label>
  );
}
export function NumberField({
  label,
  value,
  onChange,
  min,
  max,
  step = 1,
}: {
  label: string;
  value: number;
  onChange: (v: number) => void;
  min?: number;
  max?: number;
  step?: number;
}) {
  return (
    <Field label={label}>
      <input
        type="number"
        value={Number.isFinite(value) ? value : 0}
        min={min}
        max={max}
        step={step}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    </Field>
  );
}
export function Vector({
  label,
  value,
  onChange,
}: {
  label: string;
  value: number[];
  onChange: (v: number[]) => void;
}) {
  return (
    <div className="vector">
      <span>{label}</span>
      <div>
        {["X", "Y", "Z"].map((a, i) => (
          <label key={a}>
            <b>{a}</b>
            <input
              aria-label={label + " " + a}
              type="number"
              step="0.1"
              value={Math.round((value?.[i] || 0) * 1000) / 1000}
              onChange={(e) =>
                onChange(
                  (value || [0, 0, 0]).map((v, k) =>
                    k === i ? Number(e.target.value) : v,
                  ),
                )
              }
            />
          </label>
        ))}
      </div>
    </div>
  );
}
export function SaveButton({
  dirty,
  busy = false,
}: {
  dirty: boolean;
  busy?: boolean;
}) {
  return (
    <button
      className="button primary full"
      disabled={!dirty || busy}
      type="submit"
    >
      {busy ? <LoaderCircle className="spin" size={14} /> : <Check size={14} />}{" "}
      {dirty ? "Enregistrer les modifications" : "Enregistré"}
    </button>
  );
}
export function AssetIcon({
  asset,
  size = 18,
}: {
  asset?: Asset;
  size?: number;
}) {
  const kind = asset?.kind || "";
  return kind === "video" ? (
    <FileVideo size={size} />
  ) : kind === "audio" ? (
    <Music size={size} />
  ) : kind === "image" ? (
    <Image size={size} />
  ) : ["model", "model3d", "3d"].includes(kind) ? (
    <Box size={size} />
  ) : (
    <File size={size} />
  );
}
export function JsonDetail({ value }: { value: Any }) {
  const [show, setShow] = useState(false);
  return (
    <div className="json-detail">
      <button
        type="button"
        className="text-button"
        onClick={() => setShow(!show)}
      >
        {show ? "Masquer" : "Afficher"} les données
      </button>
      {show && <pre>{JSON.stringify(value, null, 2)}</pre>}
    </div>
  );
}
