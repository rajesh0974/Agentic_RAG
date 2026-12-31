import next from "eslint-config-next/core-web-vitals";
export default [
  ...next,
  { ignores: [".next/**", "test-results/**", "playwright-report/**"] },
  {
    rules: {
      "@next/next/no-html-link-for-pages": "off",
      "@next/next/no-img-element": "off",
      "react-hooks/set-state-in-effect": "off",
    },
  },
];
