import Image from "next/image";
const heading =
  /^(Confirmed scope|Open decisions — To be confirmed|Excluded scope|Optional scope|Conditional scope|Schedule|Budget|Responsibilities|Constraints|Client questions)$/;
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
        return <p key={index}>{line || "\u00a0"}</p>;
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
