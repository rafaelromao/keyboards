if(CONFIG_INPUT_PINNACLE_INTELLIMOUSE)
  zephyr_library()
  zephyr_library_sources(drivers/input/input_pinnacle_intellimouse.c)
endif()


if(CONFIG_INPUT_PINNACLE_CIRCULAR_SCROLL)
  zephyr_library_sources(drivers/input/pinnacle_circular.c)
endif()
