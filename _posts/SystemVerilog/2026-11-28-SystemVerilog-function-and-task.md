---
layout: post
title: "SystemVerilog 中的 function 与 task"
date: 2026-11-28
description: "比较 SystemVerilog function 与 task 的时间控制、返回方式、调用场景和综合条件，并说明 automatic 与 static。"
tags: [SystemVerilog, function, task]
---

`function` 和 `task` 都是可调用的子程序，用来给一段行为命名、减少重复代码。它们不是可实例化的硬件模块；`module` 才定义硬件层次和端口。两者最关键的区别是：**`function` 不能包含使调用过程等待的时间控制，`task` 可以。**

## 核心区别

| 对比项 | `function` | `task` |
|---|---|---|
| 仿真时间 | 不能用 `#`、`@`、`wait` 等让调用过程等待 | 可以延时或等待事件，也可以立即完成 |
| 返回结果 | 非 `void` 函数返回一个值；也能声明为 `void` | 没有函数式返回值，可通过 `output`、`inout`、`ref` 参数传出结果 |
| 参数 | 可以没有参数；SystemVerilog 支持 `input`、`output`、`inout`、`ref` | 同样可以没有参数，也支持这些参数方向 |
| 调用位置 | 非 `void` 函数可用于表达式；`void` 函数作为语句调用 | 作为语句调用，不能放进表达式 |
| 调用其他子程序 | 可以调用函数，不能直接调用 task | 可以调用函数或 task |
| 综合 | 内容符合综合工具支持的子集时可以综合 | 同样可能综合；仿真延时不能按原语义综合 |

`task` 可以用 `return;` 提前退出，但不能像非 `void function` 那样用 `return value;` 返回值。这里的“等待”指**仿真时间推进**，不是“是否处理时序电路”。`always_ff` 是独立的过程块，不能定义在 task 内。

## function：给计算逻辑命名

下面的函数实现 8 位无符号饱和加法：结果超过 `8'hFF` 时输出 `8'hFF`。两个调用复用同一份源码定义，但**不保证综合后只生成一份硬件**。

```verilog
module sat_add_example (
    input  logic [7:0] a0, b0, a1, b1,
    output logic [7:0] result0, result1
);
    function automatic logic [7:0] sat_add8(
        input logic [7:0] a,
        input logic [7:0] b
    );
        logic [8:0] sum;

        sum = {1'b0, a} + {1'b0, b};
        return sum[8] ? 8'hFF : sum[7:0];
    endfunction

    assign result0 = sat_add8(a0, b0);
    assign result1 = sat_add8(a1, b1);
endmodule
```

简单且只用一次的表达式直接写在 `assign` 或 `always_comb` 中通常更清楚；当计算规则较长、重复出现，或者函数名能说明意图时，再考虑封装。满足额外限制的**常量函数**还可用于参数等常量表达式。

## task：给执行流程命名

验证代码经常要等待时钟或握手，这时可以用 task。下面的 `wait_cycles` 会等待指定次数的时钟上升沿；这是仿真示例，不是可综合的延时电路。

```verilog
module task_example;
    logic clk = 0;
    always #5 clk = ~clk;

    task automatic wait_cycles(input int count);
        repeat (count) @(posedge clk);
    endtask

    initial begin
        wait_cycles(3);
        $display("已等待 3 个上升沿");
        $finish;
    end
endmodule
```

`task` 也可以完全不等待。它在验证环境中更常见，但并非“只能用于验证”：若内部行为符合工具支持的可综合子集，也可以写在 RTL 中。是否可综合应检查具体语句和目标工具，而不能只看 `function` 或 `task` 关键字。

## automatic、static 与类方法

在模块、接口、包和 program 中，子程序的默认生命周期是 `static`；可能并发或递归调用时，通常显式写 `automatic`，让每次调用拥有独立的局部变量。**类方法的生命周期始终是 `automatic`**。

类中的 `static function` 或 `static task` 表示方法属于类，而不是某个对象；这里的 `static` 与前面讨论的**局部变量生命周期**不是同一含义。类方法也可以声明为 `virtual`，使父类句柄调用时根据实际对象类型选择覆盖实现；这与 `function`、`task` 的时间规则是两个独立问题。

## Verilog-2001 与 SystemVerilog 的常见差异

| 项目 | Verilog-2001 | SystemVerilog |
|---|---|---|
| 函数参数个数 | 至少一个输入参数 | 可以没有参数 |
| 函数参数方向 | 仅 `input` | 支持 `input`、`output`、`inout`、`ref` |
| 无返回值的函数 | 不支持 `void function` | 支持 `void function` |
| 类方法 | 没有类 | 支持类中的 function/task，以及 `virtual` 等修饰 |
| 模块等作用域的默认生命周期 | `static` | 仍为 `static`；类方法是 `automatic` |

## 小结

- 需要把**计算结果用于表达式**，通常选非 `void function`。
- 需要**等待仿真事件或延时**，使用 `task`；不等待的过程也可以写成 task 或 `void function`。
- 能否综合取决于内部代码及综合工具支持；`#` 仿真延时不等于可综合的时钟周期行为。

参考：[IEEE Std 1800-2017，第 13 章 Tasks and functions](https://fpga.mit.edu/6205/_static/F25/documentation/1800-2017.pdf)；[AMD Vivado Synthesis 的 SystemVerilog 支持表](https://docs.amd.com/r/2023.2-English/ug901-vivado-synthesis/SystemVerilog-Constructs)。
