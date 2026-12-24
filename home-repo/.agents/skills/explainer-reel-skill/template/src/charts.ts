/**
 * ข้อมูลกราฟรายฉาก — ตัวเลขต้องตรงกับที่พากย์/ซับใน content
 * คีย์: slug ของเรื่อง → ลำดับฉาก (เริ่มที่ 0)
 */
export type ChartPoint = {
  label: string;
  value: number;
  /** ข้อความที่แสดง (ถ้าต้องการทศนิยมให้ตรงกับคำพากย์ เช่น 111.50) */
  display?: string;
};

export type ChartSpec = {
  title: string;
  unit: string;
  /** ป้ายสรุปมุมขวา เช่น +17% */
  badge?: string;
  points: ChartPoint[];
};

export const CHARTS: Record<string, Record<number, ChartSpec>> = {
  // ตัวอย่าง: ฉากที่ 3 (index 3) ของเรื่อง ant-ipo-reels แสดงกราฟแท่ง 2 แท่ง
  // "ant-ipo-reels": {
  //   3: {
  //     title: "ราคา ANT วันแรก",
  //     unit: "USD/หุ้น",
  //     badge: "+34%",
  //     points: [
  //       { label: "ราคาจอง", value: 83, display: "83.00" },
  //       { label: "เปิดตลาด", value: 111.5, display: "111.50" },
  //     ],
  //   },
  // },
};

export const getChart = (slug: string, index: number): ChartSpec | undefined =>
  CHARTS[slug]?.[index];
