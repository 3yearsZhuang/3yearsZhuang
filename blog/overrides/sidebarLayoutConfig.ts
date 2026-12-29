import { sidebarLayoutConfig as base } from "../sidebarConfig";
const parts = [...base.leftComponents, ...base.rightComponents];
const get = (name: string) => parts.find(part => part.type === name)!;
const list = {
  "left": [
    "profile",
    "announcement",
    "music",
    "taxonomy"
  ],
  "right": [
    "dynamic",
    "siteInfo",
    "calendar",
    "sidebarToc"
  ]
};
export default {position:"both",leftComponents:list.left.map(get),rightComponents:list.right.map(get),mobileBottomComponents:base.mobileBottomComponents.filter(part => [...list.left,...list.right].includes(part.type))};
