<script lang="ts">
  import { treemap } from "d3-hierarchy";

  import { url_for_account } from "../helpers.ts";
  import { leaf } from "../lib/account.ts";
  import { ctx } from "../stores/format.ts";
  import { get_chart_tooltip } from "./context.ts";
  import { treemap_scale } from "./helpers.ts";
  import {
    type AccountHierarchyDatum,
    type AccountHierarchyNode,
    balance_with_percentage,
  } from "./hierarchy.ts";
  import { domHelpers } from "./tooltip.ts";

  interface Props {
    data: AccountHierarchyNode;
    width: number;
    height: number;
    currency: string;
  }

  let { data, width, height, currency }: Props = $props();

  const tooltip = get_chart_tooltip();

  const tree = treemap<AccountHierarchyDatum>().paddingInner(2).round(true);
  let root = $derived(tree.size([width, height])(data.copy()));
  let leaves = $derived(
    root.leaves().filter((d) => d.value != null && d.value !== 0),
  );

  function fill(d: AccountHierarchyNode) {
    const node = d.data.dummy && d.parent ? d.parent : d;
    return $treemap_scale(
      node.depth === 1 || !node.parent
        ? node.data.account
        : node.parent.data.account,
    );
  }
</script>

<svg viewBox={`0 0 ${width.toString()} ${height.toString()}`}>
  {#each leaves as d (d.data.account)}
    {@const account = d.data.account}
    <g
      transform={`translate(${d.x0.toString()},${d.y0.toString()})`}
      {@attach tooltip.following(() => [
        balance_with_percentage($ctx, d, currency),
        domHelpers.em(account),
      ])}
    >
      <rect fill={fill(d)} width={d.x1 - d.x0} height={d.y1 - d.y0} />
      <a href={$url_for_account(account)}>
        <text
          x={(d.x1 - d.x0) / 2}
          y={(d.y1 - d.y0) / 2}
          text-anchor="middle"
          {@attach (node: SVGTextElement) => {
            // Hide account names that are too long, and show the amount
            // line below the name only if it fits too.
            const [name, amount] = node.children as unknown as [
              SVGTSpanElement,
              SVGTSpanElement,
            ];
            const width = d.x1 - d.x0;
            const height = d.y1 - d.y0;
            const name_fits =
              width > name.getComputedTextLength() + 4 && height > 14;
            const amount_fits =
              name_fits &&
              width > amount.getComputedTextLength() + 4 &&
              height > 28;
            node.style.visibility = name_fits ? "visible" : "hidden";
            amount.style.visibility = amount_fits ? "visible" : "hidden";
            name.setAttribute("dy", amount_fits ? "0em" : ".5em");
          }}
        >
          <tspan>{leaf(account)}</tspan>
          <tspan class="amount" x={(d.x1 - d.x0) / 2} dy="1.3em">
            {balance_with_percentage($ctx, d, currency)}
          </tspan>
        </text>
      </a>
    </g>
  {/each}
</svg>

<style>
  svg {
    shape-rendering: crispedges;
  }

  text {
    fill: var(--text-color-chart);
  }

  .amount {
    font-size: x-small;
  }
</style>
