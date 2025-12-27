// tailwind-config.js
tailwind.config = {
    theme: {
        extend: {
            // 自定义颜色配置
            colors: {
                primary: '#165DFF',       // 主色调：蓝色，用于主要按钮、重点内容
                secondary: '#36CFC9',     // 辅助色：青色，用于次要强调
                accent: '#722ED1',        // 强调色：紫色，用于特殊标记
                warning: '#FF7D00',       // 警告色：橙色，用于提示和警告
                danger: '#F53F3F',        // 危险色：红色，用于错误和删除操作
                success: '#00B42A',       // 成功色：绿色，用于成功状态
                neutral: {                // 中性色系列：用于文本、背景等
                    100: '#F2F3F5',       // 最浅：用于背景
                    200: '#E5E6EB',       // 浅灰：用于分隔线
                    300: '#C9CDD4',       // 中浅灰：用于边框
                    400: '#86909C',       // 中灰：用于次要文本
                    500: '#4E5969',       // 深灰：用于一般文本
                    600: '#272E3B',       // 更深灰：用于标题
                    700: '#1D2129',       // 最深：用于重要标题
                }
            },
            // 自定义字体配置
            fontFamily: {
                inter: ['Inter', 'system-ui', 'sans-serif'],  // 设置默认字体为Inter
            },
        }
    }
}