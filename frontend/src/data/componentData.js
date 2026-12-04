
export const componentData = {
  laptop: [
    {
      id: "battery",
      name: "Battery",
      category: "Power",
      function: "Supplies power to the laptop when it is unplugged.",
      reuse: "Possible reuse after professional inspection and capacity testing.",
      status: "inspection",
      checks: ["Check for swelling or deformation", "Inspect the casing", "Test battery health professionally"],
      compatibility: "Must match the laptop model, voltage and connector.",
      safety: "Do not handle, charge or reuse a swollen, hot or damaged battery.",
      route: "Professional battery assessment"
    },
    {
      id: "ram",
      name: "RAM",
      category: "Memory",
      function: "Temporarily stores data used by running applications.",
      reuse: "May be reusable in compatible laptops.",
      status: "reusable",
      checks: ["Inspect contacts", "Check for physical damage", "Test memory stability"],
      compatibility: "Check DDR generation, form factor, capacity and supported speed.",
      safety: "Avoid static electricity during handling.",
      route: "Compatibility check and memory testing"
    },
    {
      id: "ssd",
      name: "SSD / Storage",
      category: "Storage",
      function: "Stores the operating system, applications and personal files.",
      reuse: "May be reusable after health checks and secure data sanitisation.",
      status: "inspection",
      checks: ["Check drive health", "Identify storage type", "Verify data sanitisation"],
      compatibility: "Check interface, form factor and supported capacity.",
      safety: "Protect personal data before transferring or reusing the drive.",
      route: "Data protection and storage testing"
    },
    {
      id: "display",
      name: "Display",
      category: "Display",
      function: "Shows visual output from the laptop.",
      reuse: "May be reusable if the panel and connectors are undamaged.",
      status: "inspection",
      checks: ["Inspect for cracks", "Check display connectors", "Test image output"],
      compatibility: "Check size, resolution, connector and panel specifications.",
      safety: "Handle broken panels carefully; avoid sharp glass edges.",
      route: "Display inspection and compatibility check"
    },
    {
      id: "cooling_fan",
      name: "Cooling Fan",
      category: "Cooling",
      function: "Moves air to help control internal temperatures.",
      reuse: "May be reusable if the motor and blades work correctly.",
      status: "reusable",
      checks: ["Inspect fan blades", "Check for dust or obstruction", "Test rotation and noise"],
      compatibility: "Check dimensions, connector and model specifications.",
      safety: "Disconnect power before inspection.",
      route: "Cleaning and functional testing"
    },
    {
      id: "keyboard",
      name: "Keyboard",
      category: "Input",
      function: "Allows users to enter text and commands.",
      reuse: "May be reusable if keys and connections work.",
      status: "inspection",
      checks: ["Test keys", "Inspect for liquid damage", "Check ribbon cable"],
      compatibility: "Check layout, connector and laptop model.",
      safety: "Do not reconnect a wet or liquid-damaged keyboard.",
      route: "Keyboard functional testing"
    },
    {
      id: "motherboard",
      name: "Motherboard",
      category: "Main board",
      function: "Connects and coordinates the laptop's electronic components.",
      reuse: "Requires professional inspection before any reuse decision.",
      status: "professional",
      checks: ["Inspect for corrosion", "Look for burnt components", "Perform professional electrical testing"],
      compatibility: "Usually specific to the laptop model and configuration.",
      safety: "Do not attempt live circuit testing without appropriate expertise.",
      route: "Technician inspection"
    }
  ],

  mobile: [
    {
      id: "battery",
      name: "Battery",
      category: "Power",
      function: "Supplies power to the smartphone.",
      reuse: "Only consider reuse after appropriate professional testing.",
      status: "inspection",
      checks: ["Inspect for swelling", "Check physical condition", "Test battery health professionally"],
      compatibility: "Must match the phone model and battery specifications.",
      safety: "Never puncture, bend or reuse a swollen or damaged battery.",
      route: "Professional battery assessment"
    },
    {
      id: "display",
      name: "Display",
      category: "Display",
      function: "Displays images and responds to touch.",
      reuse: "May be reusable if the panel and touch functions work.",
      status: "inspection",
      checks: ["Check cracks", "Test touch response", "Inspect display connectors"],
      compatibility: "Check exact model, panel and connector specifications.",
      safety: "Handle cracked glass carefully.",
      route: "Display testing"
    },
    {
      id: "camera",
      name: "Camera Module",
      category: "Camera",
      function: "Captures photographs and videos.",
      reuse: "May be reusable after functional testing.",
      status: "reusable",
      checks: ["Inspect lens", "Test camera output", "Check connectors"],
      compatibility: "Usually model-specific.",
      safety: "Avoid touching exposed electrical contacts.",
      route: "Camera module testing"
    },
    {
      id: "speaker",
      name: "Speaker",
      category: "Audio",
      function: "Produces sound for calls, alerts and media.",
      reuse: "May be reusable if audio output is clear.",
      status: "reusable",
      checks: ["Inspect speaker mesh", "Test audio output", "Check connector"],
      compatibility: "Check phone model and module specifications.",
      safety: "Avoid moisture and excessive force.",
      route: "Audio testing"
    },
    {
      id: "charging_port",
      name: "Charging Port",
      category: "Connectivity",
      function: "Connects the phone to charging and sometimes data transfer.",
      reuse: "May be reusable after inspection and testing.",
      status: "inspection",
      checks: ["Inspect port contacts", "Check for corrosion", "Test charging and data connection"],
      compatibility: "Check connector type and phone model.",
      safety: "Do not connect power to a wet or visibly damaged port.",
      route: "Port inspection"
    },
    {
      id: "motherboard",
      name: "Motherboard",
      category: "Main board",
      function: "Connects the phone's processor, memory and other circuits.",
      reuse: "Requires professional inspection.",
      status: "professional",
      checks: ["Inspect for corrosion", "Check physical damage", "Professional circuit testing"],
      compatibility: "Usually specific to the exact phone model.",
      safety: "Avoid DIY electrical testing.",
      route: "Technician inspection"
    }
  ]
};
