/**
 * โลโก้บริษัทที่พูดถึงในคลิป — ตรวจจากข้อความฉาก
 * เพิ่มรายการที่นี่แล้ววางไฟล์ภาพใน public/brands/
 */
export type Brand = {
  /** ชื่อที่ใช้ตรวจในข้อความฉาก */
  match: RegExp;
  alt: string;
  /** ไฟล์ใน public/ */
  logo: string;
  /** โลโก้สีขาวต้อง chip = false → เทมเพลตจะวางบนแผ่น navy ให้เอง */
  chip: boolean;
  /** ความกว้างที่แสดง (px บนเฟรม 1080) */
  width: number;
};

export const BRANDS: Brand[] = [
  // ตัวอย่าง:
  // {
  //   match: /Claude|Anthropic/i,
  //   alt: "Claude",
  //   logo: "brands/claude.png",
  //   chip: true,
  //   width: 340,
  // },
];

export const findBrand = (text: string): Brand | undefined =>
  BRANDS.find((brand) => brand.match.test(text));
