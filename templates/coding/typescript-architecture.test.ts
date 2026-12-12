/**
 * Reusable self-teaching TypeScript AST architecture fitness template.
 *
 * Copy into `src/architecture.test.ts` (under Vitest). Uses the TypeScript compiler AST
 * so multi-line JSX, template expressions, comments, and relative imports are verified
 * accurately with zero regex false positives.
 */
import fs from "node:fs";
import path from "node:path";
import ts from "typescript";
import { describe, expect, it } from "vitest";

const SRC_ROOT = path.resolve(import.meta.dirname);
const MAX_PROD_MODULE_LINES = 550;
// Scoped Exception Protocol: record genuinely cohesive deep modules here with rationale
// (relative POSIX path -> reason) rather than fracturing them into shallow pass-through wrappers.
const DEEP_MODULE_EXCEPTIONS: Readonly<Record<string, string>> = {};
const GENERATED_FILES = new Set(["schema.d.ts", "openapi.json"]);

const SUPPRESSION_PATTERN =
  /(?:@ts-ignore|@ts-expect-error|@ts-nocheck|biome-ignore|eslint-disable)\b/i;

function walkProdFiles(dir: string): string[] {
  const results: string[] = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (entry.name === "__tests__" || entry.name === "node_modules") {
        continue;
      }
      results.push(...walkProdFiles(full));
      continue;
    }
    if (!/\.(?:ts|tsx)$/.test(entry.name)) {
      continue;
    }
    if (
      GENERATED_FILES.has(entry.name) ||
      /\.(?:test|spec)\.(?:ts|tsx)$/.test(entry.name) ||
      entry.name.includes(".generated.")
    ) {
      continue;
    }
    results.push(full);
  }
  return results.sort();
}

function rel(filePath: string): string {
  return path.relative(SRC_ROOT, filePath).split(path.sep).join("/");
}

function countLines(content: string): number {
  if (content === "") {
    return 0;
  }
  return content.replace(/\r?\n$/, "").split(/\r?\n/).length;
}

function parseSource(filePath: string): { content: string; sf: ts.SourceFile } {
  const content = fs.readFileSync(filePath, "utf8");
  const kind = filePath.endsWith(".tsx") ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
  const sf = ts.createSourceFile(filePath, content, ts.ScriptTarget.Latest, true, kind);
  return { content, sf };
}

function lineOf(sf: ts.SourceFile, pos: number): number {
  return sf.getLineAndCharacterOfPosition(pos).line + 1;
}

function visitAst(node: ts.Node, callback: (n: ts.Node) => void): void {
  callback(node);
  ts.forEachChild(node, (child) => visitAst(child, callback));
}

function collectImportSpecifiers(sf: ts.SourceFile): Array<{ line: number; specifier: string }> {
  const specs: Array<{ line: number; specifier: string }> = [];
  visitAst(sf, (node) => {
    if (
      (ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) &&
      node.moduleSpecifier &&
      ts.isStringLiteral(node.moduleSpecifier)
    ) {
      specs.push({ line: lineOf(sf, node.getStart(sf)), specifier: node.moduleSpecifier.text });
    } else if (
      ts.isCallExpression(node) &&
      node.expression.kind === ts.SyntaxKind.ImportKeyword &&
      node.arguments.length === 1 &&
      node.arguments[0] &&
      ts.isStringLiteral(node.arguments[0])
    ) {
      specs.push({ line: lineOf(sf, node.getStart(sf)), specifier: node.arguments[0].text });
    }
  });
  return specs;
}

const LAYER_RANK: Readonly<Record<string, number>> = {
  api: 0,
  shared: 1,
  features: 2,
  app: 3,
};

function resolveSrcRelative(filePath: string, specifier: string): string | null {
  if (specifier.startsWith("@/")) {
    return specifier.slice(2);
  }
  if (!specifier.startsWith(".")) {
    return null;
  }
  const resolved = path.resolve(path.dirname(filePath), specifier);
  const relative = path.relative(SRC_ROOT, resolved).split(path.sep).join("/");
  return relative.startsWith("..") ? null : relative;
}

function parseLayer(relative: string): { layer: string; feature: string | null } | null {
  const first = relative.split("/")[0];
  if (!first || !Object.hasOwn(LAYER_RANK, first)) {
    return null;
  }
  if (first === "features") {
    const match = /^features\/([^/]+)(?:\/|$)/.exec(relative);
    return { layer: "features", feature: match?.[1] ?? null };
  }
  return { layer: first, feature: null };
}

function collectParserComments(content: string, sf: ts.SourceFile): ts.CommentRange[] {
  const nonCommentSpans: Array<[number, number]> = [];
  visitAst(sf, (node) => {
    if (
      ts.isJsxText(node) ||
      ts.isTemplateHead(node) ||
      ts.isTemplateMiddle(node) ||
      ts.isTemplateTail(node) ||
      ts.isNoSubstitutionTemplateLiteral(node) ||
      ts.isStringLiteral(node) ||
      ts.isRegularExpressionLiteral(node)
    ) {
      const start = ts.isJsxText(node) ? node.getFullStart() : node.getStart(sf);
      nonCommentSpans.push([start, node.getEnd()]);
    }
  });
  const isInsideLiteralOrJsxText = (pos: number): boolean =>
    nonCommentSpans.some(([start, end]) => pos >= start && pos < end);

  const seen = new Map<number, ts.CommentRange>();
  const record = (ranges: readonly ts.CommentRange[] | undefined): void => {
    if (!ranges) {
      return;
    }
    for (const range of ranges) {
      if (!seen.has(range.pos) && !isInsideLiteralOrJsxText(range.pos)) {
        seen.set(range.pos, range);
      }
    }
  };
  visitAst(sf, (node) => {
    if (ts.isJsxText(node)) {
      return;
    }
    record(ts.getLeadingCommentRanges(content, node.getFullStart()));
    record(ts.getTrailingCommentRanges(content, node.getEnd()));
    // Also inspect empty JSX expression containers containing block comments
    if (ts.isJsxExpression(node) && !node.expression) {
      const innerPos = node.getStart(sf) + 1;
      record(ts.getLeadingCommentRanges(content, innerPos));
      record(ts.getTrailingCommentRanges(content, innerPos));
    }
  });
  record(ts.getLeadingCommentRanges(content, sf.endOfFileToken.getFullStart()));
  return [...seen.values()].sort((a, b) => a.pos - b.pos);
}

function isCustomCssProperty(prop: ts.ObjectLiteralElementLike): boolean {
  if (!ts.isPropertyAssignment(prop)) {
    return false;
  }
  if (ts.isStringLiteral(prop.name) || ts.isNoSubstitutionTemplateLiteral(prop.name)) {
    return /^--[a-zA-Z0-9_-]+$/.test(prop.name.text);
  }
  return false;
}

describe("TypeScript architecture fitness", () => {
  const prodFiles = walkProdFiles(SRC_ROOT);

  it("enforces cohesive module size tripwire (<= 550 LOC unless scoped exception)", () => {
    const violations: string[] = [];
    for (const file of prodFiles) {
      const relPath = rel(file);
      if (Object.hasOwn(DEEP_MODULE_EXCEPTIONS, relPath)) {
        continue;
      }
      const lineCount = countLines(fs.readFileSync(file, "utf8"));
      if (lineCount > MAX_PROD_MODULE_LINES) {
        violations.push(
          `${relPath}:1: [Principle #1] module has ${lineCount} lines ` +
            `(max ${MAX_PROD_MODULE_LINES}) -> HOW TO FIX: Split distinct responsibilities into ` +
            `cohesive sibling modules, or record a scoped deep-module rationale in ` +
            `DEEP_MODULE_EXCEPTIONS (never slice into shallow pass-through wrappers).`,
        );
      }
    }
    expect(violations).toEqual([]);
  });

  it("forbids inline lint/type suppressions in production sources", () => {
    const violations: string[] = [];
    for (const file of prodFiles) {
      const { content, sf } = parseSource(file);
      for (const range of collectParserComments(content, sf)) {
        const text = content.slice(range.pos, range.end);
        if (SUPPRESSION_PATTERN.test(text)) {
          violations.push(
            `${rel(file)}:${lineOf(sf, range.pos)}: [Principle #1] lint/type ` +
              "suppression comment -> HOW TO FIX: Fix the root typing or lint defect directly.",
          );
        }
      }
    }
    expect(violations).toEqual([]);
  });

  it("isolates global fetch() strictly inside src/api/ boundary modules", () => {
    const violations: string[] = [];
    for (const file of prodFiles) {
      const relative = rel(file);
      if (relative.startsWith("api/")) {
        continue;
      }
      const { sf } = parseSource(file);
      visitAst(sf, (node) => {
        if (!ts.isCallExpression(node)) {
          return;
        }
        const expr = node.expression;
        const isGlobalFetch =
          (ts.isIdentifier(expr) && expr.text === "fetch") ||
          (ts.isPropertyAccessExpression(expr) &&
            expr.name.text === "fetch" &&
            ts.isIdentifier(expr.expression) &&
            (expr.expression.text === "window" || expr.expression.text === "globalThis"));
        if (isGlobalFetch) {
          violations.push(
            `${relative}:${lineOf(sf, node.getStart(sf))}: [Principle #3] direct fetch() ` +
              "outside src/api/ -> HOW TO FIX: Route network I/O through src/api/.",
          );
        }
      });
    }
    expect(violations).toEqual([]);
  });

  it("isolates browser history mutations inside the router module", () => {
    const violations: string[] = [];
    for (const file of prodFiles) {
      const relative = rel(file);
      if (relative.startsWith("router/") || relative === "router.ts" || relative === "router.tsx") {
        continue;
      }
      const { sf } = parseSource(file);
      visitAst(sf, (node) => {
        if (!ts.isPropertyAccessExpression(node) || !ts.isIdentifier(node.expression)) {
          return;
        }
        const pair = `${node.expression.text}.${node.name.text}`;
        if (
          pair === "history.pushState" ||
          pair === "history.replaceState" ||
          pair === "location.hash"
        ) {
          violations.push(
            `${relative}:${lineOf(sf, node.getStart(sf))}: [Principle #3] ad-hoc ${pair} ` +
              "-> HOW TO FIX: Navigate exclusively through the typed router module.",
          );
        }
      });
    }
    expect(violations).toEqual([]);
  });

  it("forbids arbitrary inline JSX style objects (allowing only dynamic --* custom properties)", () => {
    const violations: string[] = [];
    for (const file of prodFiles) {
      if (!file.endsWith(".tsx")) {
        continue;
      }
      const { sf } = parseSource(file);
      visitAst(sf, (node) => {
        if (
          !ts.isJsxAttribute(node) ||
          node.name.getText(sf) !== "style" ||
          !node.initializer ||
          !ts.isJsxExpression(node.initializer) ||
          !node.initializer.expression
        ) {
          return;
        }
        const expr = node.initializer.expression;
        if (
          !ts.isObjectLiteralExpression(expr) ||
          expr.properties.length === 0 ||
          expr.properties.some((prop) => !isCustomCssProperty(prop))
        ) {
          violations.push(
            `${rel(file)}:${lineOf(sf, node.getStart(sf))}: [Principle #6] arbitrary inline ` +
              "JSX style -> HOW TO FIX: Use design-system primitives or CSS modules.",
          );
        }
      });
    }
    expect(violations).toEqual([]);
  });

  it("enforces unidirectional layer DAG (app -> features/* -> shared -> api) and feature isolation", () => {
    const violations: string[] = [];
    for (const file of prodFiles) {
      const relative = rel(file);
      const source = parseLayer(relative);
      if (!source) {
        continue;
      }
      const sourceRank = LAYER_RANK[source.layer] ?? 0;
      const { sf } = parseSource(file);
      for (const { line, specifier } of collectImportSpecifiers(sf)) {
        const targetRel = resolveSrcRelative(file, specifier);
        if (!targetRel) {
          continue;
        }
        const target = parseLayer(targetRel);
        if (!target) {
          continue;
        }
        const targetRank = LAYER_RANK[target.layer] ?? 0;
        if (targetRank > sourceRank) {
          violations.push(
            `${relative}:${line}: [Principle #3] upward layer import '${source.layer}/' -> ` +
              `'${target.layer}/' -> HOW TO FIX: Keep dependencies unidirectional (app -> features -> shared -> api).`,
          );
        } else if (
          source.layer === "features" &&
          target.layer === "features" &&
          source.feature &&
          target.feature &&
          source.feature !== target.feature
        ) {
          violations.push(
            `${relative}:${line}: [Principle #3] cross-feature import from ` +
              `'features/${target.feature}' -> HOW TO FIX: Move shared contracts to src/shared/.`,
          );
        }
      }
    }
    expect(violations).toEqual([]);
  });
});
