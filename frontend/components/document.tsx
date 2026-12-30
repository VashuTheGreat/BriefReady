import Image from "next/image";
const heading =
  /^(Confirmed scope|Open decisions — To be confirmed|Excluded scope|Optional scope|Conditional scope|Schedule|Budget|Responsibilities|Constraints|Client questions|Deliverables|Objectives)$/;
export function DocumentText({ text }: { text: string }) {
  return (
    <div className="document-text">
      {text.split("\n").map((line, index) => {
        if (index === 0 && line.startsWith("Project overview — "))
          return <h2 key={index}>{line.slice(19)}</h2>;
        if (heading.test(line))
          return (
            <h3 key={index} data-open={line.startsWith("Open")}>
              {line}
            </h3>
          );
        if (!line) return <div key={index} className="h-2" />;
        return <p key={index}>{line.replace(/^- /, "• ")}</p>;
      })}
    </div>
  );
}
export function PrintBrand() {
  return (
    <div className="print-brand">
      <Image src="/icon.svg" alt="" width={26} height={26} unoptimized />
      BriefReady<span>Project brief</span>
    </div>
  );
}
